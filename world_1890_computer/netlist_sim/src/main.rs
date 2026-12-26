//! netlist_sim: layer 1 of the world_1890 computer simulation. Maps a NAND/DFF netlist onto inhibit/OR cores,
//! builds the explicit balanced physical core netlist (delay chains, fan-out trees, ONE cores), checks it
//! structurally, and runs programs on it with a memory model. Usage in README.md.
mod mapper;
mod phys;
use phys::Phys;
use std::collections::HashMap;

struct Iface {
    buses: HashMap<String, Vec<usize>>,
    outs: HashMap<String, Vec<usize>>,
}

fn read_iface(path: &str) -> Iface {
    let text = std::fs::read_to_string(path).expect("iface");
    let (mut buses, mut outs) = (HashMap::new(), HashMap::new());
    for l in text.lines() {
        let t: Vec<&str> = l.split_whitespace().collect();
        if t.len() < 3 {
            continue;
        }
        let v: Vec<usize> = t[2..].iter().map(|x| x.parse().unwrap()).collect();
        if t[0] == "bus" {
            buses.insert(t[1].to_string(), v);
        } else {
            outs.insert(t[1].to_string(), v);
        }
    }
    Iface { buses, outs }
}

struct Built {
    net: mapper::Net,
    ph: Phys,
    l_addr: usize,
    r: usize,
}

fn arg<T: std::str::FromStr>(args: &[String], k: &str, d: T) -> T {
    args.iter().find_map(|a| a.strip_prefix(&format!("{k}=")).and_then(|v| v.parse().ok())).unwrap_or(d)
}

fn make(nl: &str, ifc: &Iface, lib: &mapper::Lib, k: usize, w: f64, mem: usize) -> Built {
    let mut roots: Vec<usize> = vec![];
    for n in ["addr", "wdata", "we"] {
        roots.extend(&ifc.outs[n]);
    }
    roots.sort();
    roots.dedup();
    let net = mapper::load(nl, &roots);
    let mut taps: Vec<(usize, bool)> = vec![];
    for &a in &ifc.outs["addr"] {
        taps.push((a, false));
    }
    for n in ["wdata", "we"] {
        for &x in &ifc.outs[n] {
            taps.push((x, true));
        }
    }
    let zeros = vec![0usize; net.nsrc];
    let rdata = &ifc.buses["rdata"];
    let scale: f64 = std::env::var("NS_PEN").ok().and_then(|v| v.parse().ok()).unwrap_or(0.0);
    let iters: usize = std::env::var("NS_ITERS").ok().and_then(|v| v.parse().ok()).unwrap_or(if scale > 0.0 { 4 } else { 1 });
    let mut pen = vec![0.0; net.total];
    let mut best: Option<(usize, usize, usize, phys::Phys, usize)> = None; // (total, t, l_addr, phys, r)
    let mut keep: Option<mapper::Mapped> = None;
    for it in 0..iters {
        // pass 1: memory read at level 0 to find how early the address is ready
        let m1 = mapper::map_logic(&net, lib, k, w, false, &vec![0.0; net.total], &pen);
        let p1 = phys::build(&net, &m1, &zeros, &taps);
        let l_addr = if std::env::var("NS_NOLEGAL").is_ok() { 0 } else { ifc.outs["addr"].iter().map(|&a| p1.cores[p1.taps.iter().find(|t| t.0 == a).unwrap().1].level).max().unwrap() };
        let r = if std::env::var("NS_R0").is_ok() { 0 } else { l_addr + mem };
        // pass 2: read data arrives at level r
        let mut arr = vec![0.0; net.total];
        let mut lv = zeros.clone();
        for &i in rdata {
            arr[i] = r as f64;
            lv[i] = r;
        }
        let m2 = mapper::map_logic(&net, lib, k, w, true, &arr, &pen);
        let ph = phys::build(&net, &m2, &lv, &taps);
        let tot = ph.stats.total;
        if std::env::var("NS_TRACE").is_ok() {
            eprintln!("  iter {it}: {tot} cores, T {}, A {l_addr}", ph.t);
        }
        // next penalties from the fan-out actually seen
        let mut np = vec![0.0; net.total];
        for n in 0..net.total {
            let x = m2.cid[n];
            let f = ph.fanout.get(x).cloned().unwrap_or(0);
            let derived = x >= net.nsrc;
            if f > 2 && (derived || std::env::var("NS_NOREPL").is_ok()) {
                np[n] = scale * ((f as f64) / 2.0).log2().ceil();
            }
        }
        if best.as_ref().map_or(true, |b| (tot, ph.t) < (b.0, b.1)) {
            best = Some((tot, ph.t, l_addr, ph, r));
            keep = Some(m2);
        }
        pen = np;
    }
    let _ = keep;
    let (_, _, l_addr, ph, r) = best.unwrap();
    Built { net, ph, l_addr, r }
}

fn verify(b: &Built) {
    let net = &b.net;
    let ph = &b.ph;
    if ph.cores.is_empty() { return; }
    ph.check().expect("structure");
    let mut seed = 0x9e37_79b9_7f4a_7c15u64;
    let mut rnd = || {
        seed ^= seed << 13;
        seed ^= seed >> 7;
        seed ^= seed << 17;
        seed
    };
    for _ in 0..200 {
        let mut nv = vec![0u64; net.total];
        let mut pv = vec![0u64; ph.cores.len()];
        for s in 0..net.nsrc {
            nv[s] = rnd();
            for &c in &ph.copies[s] {
                pv[c] = nv[s];
            }
        }
        for n in net.first..net.total {
            let (a, c) = net.gates[n];
            nv[n] = !(nv[a] & nv[c]);
        }
        ph.eval(&mut pv);
        for (j, &d) in net.dff_d.iter().enumerate() {
            for &c in &ph.capture[j] {
                assert_eq!(nv[d], pv[c], "register {j} differs");
            }
        }
        for &(w, c) in &ph.taps {
            assert_eq!(nv[w], pv[c], "output w{w} differs");
        }
    }
}

fn report(b: &Built) {
    let s = &b.ph.stats;
    println!("physical netlist: {} cores = gates {} + NOT {} + ONE {} + delay chain {} + fan-out copies {}", s.total, s.gates, s.nots, s.ones, s.chain, s.extra);
    println!("  T = {} levels (even), address ready at level {}, read data enters at level {} (memory {} levels)", b.ph.t, b.l_addr, b.r, b.r - b.l_addr);
    let mut cl = b.ph.cap_levels.clone();
    cl.sort();
    cl.dedup();
    println!("  register write strobes at {} distinct levels: {:?}", cl.len(), cl);
    println!("  fan-out legalisation: {} consumer moves in {} passes; structure checked, 12,800 random vectors equal to the NAND netlist", s.bumps, s.iters);
}

struct Machine {
    ram: Vec<u8>,
    rom: Vec<u8>,
    arm: Vec<(u8, u8)>,
}
const ARM_BASE: usize = 0x0FF0;
impl Machine {
    // 14-bit address (MEMORY_MAP.md): RAM below NS_RAM bytes (default 4080, the old map; 256 for the planned machine),
    // arm window 0x0FF0-0x0FFF, ROM 0x1000-0x2FFF (8 KiB, two banks), everything else unmapped (reads 0, writes ignored).
    fn ram_limit() -> usize {
        std::env::var("NS_RAM").ok().and_then(|v| v.parse().ok()).unwrap_or(ARM_BASE).min(ARM_BASE)
    }
    fn peek(&self, a: usize) -> u8 {
        let a = a & 0x3FFF;
        if a < Self::ram_limit() {
            self.ram[a]
        } else if (0x1000..0x3000).contains(&a) {
            *self.rom.get(a - 0x1000).unwrap_or(&0)
        } else {
            0
        }
    }
    fn wr(&mut self, a: usize, v: u8) {
        let a = a & 0x3FFF;
        if a < Self::ram_limit() {
            self.ram[a] = v;
        } else if (ARM_BASE..0x1000).contains(&a) {
            self.arm.push(((a - ARM_BASE) as u8, v));
        }
    }
}

fn unhex(s: &str) -> Vec<u8> {
    (0..s.len() / 2).map(|i| u8::from_str_radix(&s[2 * i..2 * i + 2], 16).unwrap()).collect()
}

struct Prog {
    ram: Vec<u8>,
    rom: Vec<u8>,
    ticks: usize,
    fram: Vec<u8>,
    arm: Vec<(u8, u8)>,
}

fn load_prog(path: &str) -> Prog {
    let text = std::fs::read_to_string(path).expect("program");
    let mut p = Prog { ram: vec![], rom: vec![], ticks: 0, fram: vec![], arm: vec![] };
    let mut lines = text.lines();
    while let Some(l) = lines.next() {
        let t: Vec<&str> = l.split_whitespace().collect();
        match t[0] {
            "ram" => p.ram = unhex(t[1]),
            "rom" => p.rom = unhex(t[1]),
            "ticks" => p.ticks = t[1].parse().unwrap(),
            "fram" => p.fram = unhex(t[1]),
            "arm" => {
                for _ in 0..t[1].parse::<usize>().unwrap() {
                    let l = lines.next().unwrap();
                    let mut it = l.split_whitespace().map(|x| x.parse::<u8>().unwrap());
                    p.arm.push((it.next().unwrap(), it.next().unwrap()));
                }
            }
            _ => {}
        }
    }
    p
}

fn bus(v: &[u64], ids: &[usize]) -> usize {
    ids.iter().enumerate().map(|(i, &c)| ((v[c] & 1) as usize) << i).sum()
}

fn run_prog(b: &Built, ifc: &Iface, p: &Prog) -> (usize, bool, String) {
    let ph = &b.ph;
    let net = &b.net;
    let mut m = Machine { ram: p.ram.clone(), rom: p.rom.clone(), arm: vec![] };
    let tap = |w: usize| ph.taps.iter().find(|t| t.0 == w).unwrap().1;
    let addr: Vec<usize> = ifc.outs["addr"].iter().map(|&w| tap(w)).collect();
    let wdata: Vec<usize> = ifc.outs["wdata"].iter().map(|&w| tap(w)).collect();
    let we = tap(ifc.outs["we"][0]);
    let rdata: Vec<usize> = ifc.buses["rdata"].clone();
    let reset = ifc.buses["reset"][0];
    let nreg = net.dff_d.len();
    let mut v = vec![0u64; ph.cores.len()];
    let mut state = vec![0u64; nreg];
    let probe = std::env::var("NS_PROBE").is_ok();
    let mut used = 0usize;
    let mut tick = |v: &mut Vec<u64>, state: &mut Vec<u64>, m: &mut Machine, rs: bool, used: &mut usize| {
        for j in 0..nreg {
            for &c in &ph.copies[net.nin + j] {
                v[c] = state[j];
            }
        }
        for &c in &ph.copies[reset] {
            v[c] = rs as u64;
        }
        for &i in &rdata {
            for &c in &ph.copies[i] {
                v[c] = 0;
            }
        }
        ph.eval(v);
        let a = bus(v, &addr);
        let d = m.peek(a);
        for (k, &i) in rdata.iter().enumerate() {
            for &c in &ph.copies[i] {
                v[c] = ((d >> k) & 1) as u64;
            }
        }
        ph.eval(v);
        if probe && !rs {
            // does the read data change anything this tick? flip every bit and compare captures and write
            let base: Vec<u64> = (0..nreg).map(|j| v[ph.capture[j][0]] & 1).collect();
            let (bw, bd) = (v[we] & 1, bus(v, &wdata));
            let mut w = v.clone();
            for (k, &i) in rdata.iter().enumerate() {
                for &c in &ph.copies[i] {
                    w[c] = (((d ^ 0xFF) >> k) & 1) as u64;
                }
            }
            ph.eval(&mut w);
            let diff = (0..nreg).any(|j| (w[ph.capture[j][0]] & 1) != base[j]) || (w[we] & 1) != bw || (bw == 1 && bus(&w, &wdata) != bd);
            if diff { *used += 1; }
        }
        if v[we] & 1 == 1 && !rs {
            m.wr(a, bus(v, &wdata) as u8);
        }
        for j in 0..nreg {
            state[j] = v[ph.capture[j][0]] & 1;
        }
    };
    tick(&mut v, &mut state, &mut m, true, &mut used);
    for _ in 0..p.ticks {
        tick(&mut v, &mut state, &mut m, false, &mut used);
    }
    if probe {
        println!("  read data used in {} of {} ticks ({:.1} %)", used, p.ticks, 100.0 * used as f64 / p.ticks as f64);
    }
    let ok_ram = m.ram == p.fram;
    let ok_arm = m.arm == p.arm;
    (p.ticks, ok_ram && ok_arm, format!("ram {} arm {} ({} writes)", if ok_ram { "equal" } else { "DIFFERENT" }, if ok_arm { "equal" } else { "DIFFERENT" }, m.arm.len()))
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let cmd = args.get(1).map(|s| s.as_str()).unwrap_or("");
    match cmd {
        "build" | "run" => {
            let nl = &args[2];
            let ifc = read_iface(&args[3]);
            let k: usize = arg(&args, "k", 4);
            let w: f64 = arg(&args, "w", 8.0);
            let mem: usize = arg(&args, "mem", 6);
            let lib = mapper::build_lib(12);
            let mut b = make(nl, &ifc, &lib, k, w, mem);
            verify(&b);
            report(&b);
            // fault injection. NS_FAULT=p: every core sticks with probability p.
            // NS_X=x: per-type probability from the fitted gate tails at spread scale x (TOLERANCES.md):
            // probit z = a + b x for NOT (inhibit with a ONE core), inhibit, OR (OR and delay buffers).
            let fp = std::env::var("NS_FAULT").ok().and_then(|v| v.parse::<f64>().ok());
            let fx = std::env::var("NS_X").ok().and_then(|v| v.parse::<f64>().ok());
            if fp.is_some() || fx.is_some() {
                let phi = |z: f64| 0.5 * erfc_(-z / std::f64::consts::SQRT_2);
                let pk = |c: &phys::PCore| -> f64 {
                    if let Some(p) = fp { return if matches!(c.k, phys::PK::Src) { 0.0 } else { p }; }
                    let x = fx.unwrap();
                    match c.k {
                        phys::PK::Src | phys::PK::One => 0.0,
                        phys::PK::Inh if c.is_not => phi(-5.149 + 1.842 * x),
                        phys::PK::Inh => phi(-5.3 + 1.908 * x),
                        phys::PK::Or | phys::PK::Dly => phi(-5.86 + 2.009 * x),
                    }
                };
                let mut s: u64 = std::env::var("NS_SEED").ok().and_then(|v| v.parse::<u64>().ok()).unwrap_or(1).wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1;
                let mut nf = 0;
                let mut expect = 0.0;
                let ps: Vec<f64> = b.ph.cores.iter().map(|c| pk(c)).collect();
                b.ph.stuck = ps.iter().map(|&p| {
                    expect += p;
                    s ^= s >> 12; s ^= s << 25; s ^= s >> 27;
                    let x = (s.wrapping_mul(0x2545_F491_4F6C_DD1D) >> 11) as f64 / (1u64 << 53) as f64;
                    if x < p { nf += 1; if x < p / 2.0 { 1 } else { 2 } } else { 0 }
                }).collect();
                println!("fault injection: {nf} of {} cores stuck (expected {expect:.2}, no-fault chance {:.0}%)", b.ph.cores.len(), 100.0 * (-expect).exp());
            }
            if cmd == "run" {
                for pth in &args[4..] {
                    if pth.contains('=') {
                        continue;
                    }
                    let p = load_prog(pth);
                    let t0 = std::time::Instant::now();
                    let (ticks, ok, msg) = run_prog(&b, &ifc, &p);
                    println!("{pth}: {ticks} ticks, {} ({:.1}s) -> {}", msg, t0.elapsed().as_secs_f64(), if ok { "PASS" } else { "FAIL" });
                }
            }
        }
        _ => eprintln!("usage: netlist_sim build|run <netlist> <iface> [k=4 w=4 mem=6] [prog...]"),
    }
}

fn erfc_(x: f64) -> f64 {
    // Numerical Recipes erfcc, relative error below 1.2e-7
    let z = x.abs();
    let t = 1.0 / (1.0 + 0.5 * z);
    let r = t * (-z * z - 1.26551223 + t * (1.00002368 + t * (0.37409196 + t * (0.09678418 + t * (-0.18628806 + t * (0.27886807 + t * (-1.13520398 + t * (1.48851587 + t * (-0.82215223 + t * 0.17087277))))))))).exp();
    if x >= 0.0 { r } else { 2.0 - r }
}
