//! netlist_sim: layer 1 of the world_1890 computer simulation. Maps a NAND/DFF netlist onto inhibit/OR cores,
//! builds the explicit balanced physical core netlist (delay chains, fan-out trees, ONE cores), checks it
//! structurally, and runs programs on it with a memory model. Usage in README.md.
mod analog;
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
    for n in ["addr", "wdata", "we", "hold", "wstrobe"] {
        if let Some(w) = ifc.outs.get(n) { roots.extend(w); }
    }
    roots.sort();
    roots.dedup();
    let net = mapper::load(nl, &roots);
    let mut taps: Vec<(usize, bool)> = vec![];
    for &a in &ifc.outs["addr"] {
        taps.push((a, false));
    }
    for n in ["wdata", "we", "hold", "wstrobe"] {
        if let Some(w) = ifc.outs.get(n) { for &x in w { taps.push((x, true)); } }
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
        // NS_SRCLVL=k: register outputs arrive at level k (the reader tree below a stored cell's Q core)
        let srclvl: usize = std::env::var("NS_SRCLVL").ok().and_then(|v| v.parse().ok()).unwrap_or(0);
        if let Ok(f) = std::env::var("NS_SRCLVL_FILE") {
            // one level per register (reader tree depth below its stored cell), one number per line
            for (j, l) in std::fs::read_to_string(f).unwrap().lines().enumerate() { let l: usize = l.trim().parse().unwrap(); arr[net.nin + j] = l as f64; lv[net.nin + j] = l; }
        }
        if srclvl > 0 { for j in 0..net.dff_d.len() { arr[net.nin + j] = srclvl as f64; lv[net.nin + j] = srclvl; } }
        if let Some(sb) = ifc.buses.get("strobe") {
            // strobe pulses arrive at levels 16 and T (NS_STROBE_T, default 26): the gate inputs sit one level below
            let tt: usize = std::env::var("NS_STROBE_T").ok().and_then(|v| v.parse().ok()).unwrap_or(26);
            for (q, &i) in sb.iter().enumerate() { let cell: usize = std::env::var("NS_CELL").ok().and_then(|v| v.parse().ok()).unwrap_or(0); let l = if q == 0 { 15 } else { tt - cell - 1 }; arr[i] = l as f64; lv[i] = l; }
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
    println!("  (core list holds {} entries incl. {} sources)", b.ph.cores.len(), b.ph.nsrc);
    println!("  T = {} levels (even), address ready at level {}, read data enters at level {} (memory {} levels)", b.ph.t, b.l_addr, b.r, b.r - b.l_addr);
    let mut cl = b.ph.cap_levels.clone();
    cl.sort();
    cl.dedup();
    println!("  register write strobes at {} distinct levels: {:?}", cl.len(), cl);
    let mut hist = std::collections::BTreeMap::new();
    for j in 0..b.net.dff_d.len() { *hist.entry(b.ph.copies[b.net.nin + j].len()).or_insert(0usize) += 1; }
    println!("  register copies (readers) per register: {:?}", hist);
    if let Ok(f) = std::env::var("NS_COPIES_OUT") {
        let v: Vec<String> = (0..b.net.dff_d.len()).map(|j| format!("{} {}", b.ph.copies[b.net.nin + j].len(), b.ph.cap_levels[j])).collect();
        std::fs::write(f, v.join("\n")).unwrap();
    }
    if let Ok(f) = std::env::var("NS_PHYS_OUT") { dump_phys(&b.ph, b.net.nin, b.net.dff_d.len(), &f); }
    for &l in &cl {
        let (regs, copies) = b.ph.cap_levels.iter().enumerate().filter(|(_, &x)| x == l).fold((0, 0), |a, (j, _)| (a.0 + 1, a.1 + b.ph.copies[b.net.nin + j].len()));
        println!("    level {l}: {regs} registers, {copies} register copy cores to write");
    }
    println!("  fan-out legalisation: {} consumer moves in {} passes; structure checked, 12,800 random vectors equal to the NAND netlist", s.bumps, s.iters);
}

/// Tape reader and punch ports (TAPE_MACHINE.md, port window 0x0FE0-0x0FE1): same behaviour as isa_additions/tape_device.py.
/// 0x0FE0 R = row under the fingers, W = punch data latch; 0x0FE1 R = status (bit0 reader ready, bit1 punch ready, bit2 reader tape out),
/// W = control (bit0 strike, bit1 punch feed, bit2 reader feed; a 0 to 1 edge starts the action). A channel goes not-ready 2 ticks after its command.
struct Tape {
    src: Vec<u8>,
    spos: usize,
    dst: Vec<u8>,
    latch: u8,
    ctl: u8,
    t: [Option<u32>; 2],
    dur: [u32; 2],
    d_feed: u32,
    d_strike: u32,
    d_pfeed: u32,
    errors: std::cell::RefCell<Vec<String>>,
}
impl Tape {
    fn new(src: Vec<u8>, tick_ms: f64, feed_ms: f64, strike_ms: f64) -> Tape {
        let k = 1.0 / tick_ms;
        Tape { src, spos: 0, dst: vec![], latch: 0, ctl: 0, t: [None, None], dur: [0, 0],
               d_feed: ((feed_ms + 5.0) * k).round() as u32, d_strike: (strike_ms * k).round() as u32, d_pfeed: (feed_ms * k).round() as u32,
               errors: Default::default() }
    }
    fn tick(&mut self) {
        for c in 0..2 {
            if let Some(t) = self.t[c] {
                self.t[c] = if t + 1 >= 2 + self.dur[c] { None } else { Some(t + 1) };
            }
        }
    }
    fn ready(&self, c: usize) -> bool { self.t[c].map_or(true, |t| t < 2) }
    fn read(&self, a: usize) -> u8 {
        match a {
            0x0FE0 => {
                if !self.ready(0) { self.errors.borrow_mut().push("read data while reader moving".into()); return 0xA5; }
                *self.src.get(self.spos).unwrap_or(&0)
            }
            0x0FE1 => (self.ready(0) as u8) | (self.ready(1) as u8) << 1 | ((self.spos >= self.src.len()) as u8) << 2,
            _ => 0,
        }
    }
    fn write(&mut self, a: usize, v: u8) {
        if a == 0x0FE0 {
            if !self.ready(1) { self.errors.borrow_mut().push("data latch changed while punching".into()); }
            self.latch = v;
        } else if a == 0x0FE1 {
            let rise = v & !self.ctl;
            self.ctl = v;
            if rise & 1 != 0 {
                if self.t[1].is_some() { self.errors.borrow_mut().push("strike while punch busy".into()); }
                else { self.dst.push(self.latch); self.t[1] = Some(0); self.dur[1] = self.d_strike; }
            }
            if rise & 2 != 0 {
                if self.t[1].map_or(false, |t| t >= 2) { self.errors.borrow_mut().push("punch feed while busy".into()); }
                else { self.t[1] = Some(0); self.dur[1] = self.d_pfeed; }
            }
            if rise & 4 != 0 {
                if self.t[0].map_or(false, |t| t >= 2) { self.errors.borrow_mut().push("reader feed while busy".into()); }
                else { self.spos += 1; self.t[0] = Some(0); self.dur[0] = self.d_feed; }
            }
        }
    }
}
struct Machine {
    ram: Vec<u8>,
    rom: Vec<u8>,
    arm: Vec<(u8, u8)>,
    tape: Option<Tape>,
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
        if let Some(t) = &self.tape { if a == 0x0FE0 || a == 0x0FE1 { return t.read(a); } }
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
        if let Some(t) = self.tape.as_mut() { if a == 0x0FE0 || a == 0x0FE1 { t.write(a, v); return; } }
        if a < Self::ram_limit() {
            self.ram[a] = v;
        } else if (ARM_BASE..0x1000).contains(&a) {
            self.arm.push(((a - ARM_BASE) as u8, v));
        }
    }
}


fn inject(ph: &mut Phys, salt: u64) -> (usize, f64) {
    // NS_FAULT=p: every core sticks with probability p. NS_X=x: per-type probability from the fitted gate tails at spread
    // scale x (TOLERANCES.md): probit z = a + b x for NOT (inhibit with a ONE core), inhibit, OR (OR and delay buffers).
    let fp = std::env::var("NS_FAULT").ok().and_then(|v| v.parse::<f64>().ok());
    let fx = std::env::var("NS_X").ok().and_then(|v| v.parse::<f64>().ok());
    if fp.is_none() && fx.is_none() {
        return (0, 0.0);
    }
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
    let mut s: u64 = std::env::var("NS_SEED").ok().and_then(|v| v.parse::<u64>().ok()).unwrap_or(1).wrapping_add(salt * 7919).wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1;
    let (mut nf, mut expect) = (0, 0.0);
    let ps: Vec<f64> = ph.cores.iter().map(|c| pk(c)).collect();
    ph.stuck = ps.iter().map(|&p| {
        expect += p;
        s ^= s >> 12; s ^= s << 25; s ^= s >> 27;
        let x = (s.wrapping_mul(0x2545_F491_4F6C_DD1D) >> 11) as f64 / (1u64 << 53) as f64;
        if x < p { nf += 1; if x < p / 2.0 { 1 } else { 2 } } else { 0 }
    }).collect();
    (nf, expect)
}

/// Memory built from cores (Layer 3): `memsel` decode and `memout` read-out run as physical core networks; ROM is a core rope
/// (a stored 1 is a sense wire threaded through the word core), RAM is a word-organised plane. Behavioural parts: the
/// rope/RAM cores themselves (one bit per word core per wire), which are not yet faulted.
/// Physical netlist dump for the CAD generators (cad/cpu/gen_cpu.py): cores, copies, captures, taps.
fn dump_phys(ph: &Phys, nin: usize, nreg: usize, f: &str) {
    let mut o = String::new();
    o.push_str(&format!("T {} nin {} nsrc {} nreg {} ncores {}\n", ph.t, nin, ph.nsrc, nreg, ph.cores.len()));
    for (i, c) in ph.cores.iter().enumerate() {
        o.push_str(&format!("core {} {:?} {} {} {} {} {}\n", i, c.k, c.a, c.b, c.level, c.is_not as u8, ph.ext_users[i]));
    }
    for (s, cs) in ph.copies.iter().enumerate() {
        let v: Vec<String> = cs.iter().map(|x| x.to_string()).collect();
        o.push_str(&format!("copies {} {}\n", s, v.join(" ")));
    }
    for (j, cs) in ph.capture.iter().enumerate() {
        let v: Vec<String> = cs.iter().map(|x| x.to_string()).collect();
        o.push_str(&format!("capture {} {} {}\n", j, ph.cap_levels[j], v.join(" ")));
    }
    for (w, c) in ph.taps.iter() { o.push_str(&format!("tap {} {}\n", w, c)); }
    std::fs::write(f, o).unwrap();
}

struct CombBlock {
    ph: Phys,
    ifc: Iface,
}
impl CombBlock {
    fn new(nl: &str, ifp: &str, k: usize, w: f64) -> CombBlock {
        let ifc = read_iface(ifp);
        let lib = mapper::build_lib(12);
        let mut roots: Vec<usize> = ifc.outs.values().flatten().cloned().collect();
        roots.sort();
        roots.dedup();
        let net = mapper::load(nl, &roots);
        let lv = vec![0usize; net.nsrc];
        let arr = vec![0.0; net.total];
        let pen = vec![0.0; net.total];
        let m = mapper::map_logic(&net, &lib, k, w, true, &arr, &pen);
        let taps: Vec<(usize, bool)> = roots.iter().map(|&x| (x, false)).collect();
        let ph = phys::build(&net, &m, &lv, &taps);
        if let Ok(dir) = std::env::var("NS_MEMDUMP") {
            let name = std::path::Path::new(nl).file_name().unwrap().to_string_lossy().replace(".netlist.txt", "");
            dump_phys(&ph, net.nin, 0, &format!("{dir}/{name}.phys.txt"));
        }
        CombBlock { ph, ifc }
    }
    fn run(&self, ins: &[(&str, Vec<u64>)]) -> HashMap<String, Vec<u64>> {
        let mut v = vec![0u64; self.ph.cores.len()];
        for (name, vals) in ins {
            for (&w, &x) in self.ifc.buses[*name].iter().zip(vals) {
                for &c in &self.ph.copies[w] {
                    v[c] = x;
                }
            }
        }
        self.ph.eval(&mut v);
        self.ifc.outs.iter().map(|(n, ws)| (n.clone(), ws.iter().map(|&w| v[self.ph.taps.iter().find(|t| t.0 == w).unwrap().1] & 1).collect())).collect()
    }
}
struct MemCores {
    sel: CombBlock,
    out: CombBlock,
}
impl MemCores {
    fn new(args: &[String]) -> MemCores {
        let d = std::env::var("NS_MEMDIR").unwrap_or("data/mem".to_string());
        let k: usize = arg(args, "k", 4);
        let w: f64 = arg(args, "w", 8.0);
        MemCores { sel: CombBlock::new(&format!("{d}/memsel.netlist.txt"), &format!("{d}/memsel.iface.txt"), k, w), out: CombBlock::new(&format!("{d}/memout.netlist.txt"), &format!("{d}/memout.iface.txt"), k, w) }
    }
    fn decode(&self, a: usize, we: u64) -> HashMap<String, Vec<u64>> {
        self.sel.run(&[("a", (0..14).map(|i| ((a >> i) & 1) as u64).collect()), ("we", vec![we])])
    }
    // ROM word index of crossing (row r, column c): rows are a1..a6, columns {a7,a8,a9} + 8*{a10,a11,a13}
    fn rom_word(r: usize, c: usize) -> usize {
        let (cl, ch) = (c & 7, c >> 3);
        let a = (r << 1) | (cl << 7) | ((ch & 1) << 10) | (((ch >> 1) & 1) << 11) | (((ch >> 2) & 1) << 13);
        let a = if a & 0x2000 != 0 { a } else { a | 0x1000 };
        (a - 0x1000) >> 1
    }
    fn read(&self, a: usize, we: u64, m: &Machine) -> u8 {
        let a = a & 0x3FFF;
        let o = self.decode(a, we);
        let (rr, rc) = (&o["romrow"], &o["romcol"]);
        // ROM: sense group g = column/4 (256 word cores per sense wire); s0[g*16+k] = OR over selected words of bit k
        let mut s0 = vec![0u64; 256];
        for r in 0..64 {
            if rr[r] == 0 { continue; }
            for c in 0..64 {
                if rc[c] == 0 { continue; }
                let wi = Self::rom_word(r, c);
                if wi >= m.rom.len() / 2 { continue; }
                let word = m.rom[2 * wi] as u64 | (m.rom[2 * wi + 1] as u64) << 8;
                for k in 0..16 {
                    s0[(c / 4) * 16 + k] |= (word >> k) & 1;
                }
            }
        }
        let mut ramd = 0u8;
        for x in 0..16 {
            for y in 0..16 {
                if o["ramrow"][x] != 0 && o["ramcol"][y] == 0 { ramd |= m.ram[x * 16 + y]; }
            }
        }
        let r = self.out.run(&[("s0", s0), ("a0", vec![(a & 1) as u64]), ("ramd", (0..8).map(|k| ((ramd >> k) & 1) as u64).collect())]);
        (0..8).map(|k| (r["rdata"][k] as u8) << k).sum()
    }
    fn write(&self, a: usize, v: u8, m: &mut Machine) {
        let o = self.decode(a & 0x3FFF, 1);
        if o["ramwe"][0] != 0 {
            for x in 0..16 {
                for y in 0..16 {
                    if o["ramrow"][x] != 0 && o["ramcol"][y] == 0 { m.ram[x * 16 + y] = v; }
                }
            }
        }
        for l in 0..16 {
            if o["armstrobe"][l] != 0 { m.arm.push((l as u8, v)); }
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
    tapesrc: Vec<u8>,
    tapedst: Vec<u8>,
    tape_ms: [f64; 3],
    has_tape: bool,
}

fn load_prog(path: &str) -> Prog {
    let text = std::fs::read_to_string(path).expect("program");
    let mut p = Prog { ram: vec![], rom: vec![], ticks: 0, fram: vec![], arm: vec![], tapesrc: vec![], tapedst: vec![], tape_ms: [1.4, 40.0, 30.0], has_tape: false };
    let mut lines = text.lines();
    while let Some(l) = lines.next() {
        let t: Vec<&str> = l.split_whitespace().collect();
        match t[0] {
            "ram" => p.ram = unhex(t[1]),
            "rom" => p.rom = unhex(t[1]),
            "ticks" => p.ticks = t[1].parse().unwrap(),
            "fram" => p.fram = unhex(t[1]),
            "tapesrc" => { p.tapesrc = unhex(t[1]); p.has_tape = true; }
            "tapedst" => p.tapedst = if t.len() > 1 { unhex(t[1]) } else { vec![] },
            "tickms" => p.tape_ms[0] = t[1].parse().unwrap(),
            "feedms" => p.tape_ms[1] = t[1].parse().unwrap(),
            "strikems" => p.tape_ms[2] = t[1].parse().unwrap(),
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

fn arg_env<T: std::str::FromStr>(k: &str, d: T) -> T {
    std::env::var(k).ok().and_then(|v| v.parse().ok()).unwrap_or(d)
}

fn bus(v: &[u64], ids: &[usize]) -> usize {
    ids.iter().enumerate().map(|(i, &c)| ((v[c] & 1) as usize) << i).sum()
}

fn run_prog(b: &Built, ifc: &Iface, p: &Prog, mc: Option<&MemCores>) -> (usize, bool, String) {
    let ph = &b.ph;
    let net = &b.net;
    let mut m = Machine { ram: p.ram.clone(), rom: p.rom.clone(), arm: vec![], tape: if p.has_tape { Some(Tape::new(p.tapesrc.clone(), p.tape_ms[0], p.tape_ms[1], p.tape_ms[2])) } else { None } };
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
    let strobe_in: Vec<usize> = ifc.buses.get("strobe").cloned().unwrap_or_default();
    let wtaps: Vec<usize> = ifc.outs.get("wstrobe").map(|w| w.iter().map(|&x| tap(x)).collect()).unwrap_or_default();
    let hold_tap: Option<usize> = ifc.outs.get("hold").map(|w| tap(w[0]));
    let wait_cnt = std::cell::Cell::new(0usize);
    let real_cnt = std::cell::Cell::new(0usize);
    let st_idx: Vec<usize> = ifc.outs["st"].iter().map(|&w| w - net.nin).collect();
    let mut st_stat = vec![(0usize, 0usize); 64];
    let ir_idx: Vec<usize> = ifc.outs["ir"].iter().map(|&w| w - net.nin).collect();
    let mut sir: std::collections::BTreeMap<(usize, usize), (usize, usize)> = Default::default();
    // memory data register (NS_MDR=always|cmp|st|oracle): read data comes from the MDR, loaded in a wait tick in which no register
    // changes; wait ticks are counted. Build with NS_R0=1 so that the read data enters at level 0.
    let mdr_mode = std::env::var("NS_MDR").unwrap_or_default();
    let mut mdr: u8 = 0;
    let mut mdr_tag: usize = usize::MAX;
    let mut waits = 0usize;
    let st_wait: u64 = std::env::var("NS_STWAIT").ok().and_then(|x| u64::from_str_radix(x.trim_start_matches("0x"), 16).ok()).unwrap_or(u64::MAX);
    // layer 2: analog check of selected ticks (NS_ANALOG=1; NS_ASTART first tick, NS_ASTRIDE spacing, NS_ATICKS how many)
    let mut an = if std::env::var("NS_ANALOG").is_ok() { Some(analog::Analog::new(ph, net.nin, analog::parse_mode())) } else { None };
    let (a_start, a_stride, a_max): (usize, usize, usize) = (arg_env("NS_ASTART", 1), arg_env("NS_ASTRIDE", 1), arg_env("NS_ATICKS", 20));
    let mut tno = 0usize;
    let mut tick = |v: &mut Vec<u64>, state: &mut Vec<u64>, m: &mut Machine, rs: bool, used: &mut usize| {
        for j in 0..nreg {
            for &c in &ph.copies[net.nin + j] {
                v[c] = state[j];
            }
        }
        for &c in &ph.copies[reset] {
            v[c] = rs as u64;
        }
        for &i in &strobe_in {
            for &c in &ph.copies[i] { v[c] = 1; }
        }
        for &i in &rdata {
            for &c in &ph.copies[i] {
                v[c] = if mdr_mode.is_empty() { 0 } else { mdr as u64 >> rdata.iter().position(|&x| x == i).unwrap() & 1 };
            }
        }
        ph.eval(v);
        let a = bus(v, &addr);
        let mut d = if let Some(mc) = mc { mc.read(a, v[we] & 1, m) } else { m.peek(a) };
        if !mdr_mode.is_empty() && !rs {
            let stv = st_idx.iter().enumerate().map(|(k, &j)| (state[j] as usize) << k).sum::<usize>();
            let wait = match mdr_mode.as_str() {
                "always" => true,
                "cmp" => mdr_tag != a,
                "st" => (st_wait >> stv) & 1 == 1,
                "pred" => (stv & (1 | 2 | 8 | 16)) != 0 || (stv & 4 != 0 && state[ir_idx[12]] == 1),
                _ => false,
            };
            if wait { waits += 1; mdr = d as u8; mdr_tag = a; }
            d = mdr;
        }
        for (k, &i) in rdata.iter().enumerate() {
            for &c in &ph.copies[i] {
                v[c] = ((d >> k) & 1) as u64;
            }
        }
        ph.eval(v);
        if let Some(a) = an.as_mut() {
            if tno >= a_start && (tno - a_start) % a_stride == 0 && a.ticks < a_max {
                a.tick(ph, v, tno);
                if a.closed {
                    for &(cc, b) in &a.out {
                        if ((v[cc] & 1) == 1) != b { a.diverged += 1; }
                        v[cc] = b as u64;
                    }
                }
            }
        }
        tno += 1;
        let held = hold_tap.map_or(false, |h| v[h] & 1 == 1 && !rs);
        if held { wait_cnt.set(wait_cnt.get() + 1); } else if !rs { real_cnt.set(real_cnt.get() + 1); }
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
            let sv = st_idx.iter().enumerate().map(|(k, &j)| (state[j] as usize) << k).sum::<usize>(); st_stat[sv].0 += 1; if diff { st_stat[sv].1 += 1; }
            let iv = ir_idx.iter().enumerate().map(|(k, &j)| (state[j] as usize) << k).sum::<usize>(); let e = sir.entry((sv, iv)).or_insert((0, 0)); e.0 += 1; if diff { e.1 += 1; }
        }
        if v[we] & 1 == 1 && !rs {
            mdr_tag = usize::MAX;
            if let Some(mc) = mc { mc.write(a, bus(v, &wdata) as u8, m); } else { m.wr(a, bus(v, &wdata) as u8); }
        }
        if !rs { if let Some(t) = m.tape.as_mut() { t.tick(); } }
        let gated = std::env::var("NS_GATED").is_ok() && held;
        for j in 0..nreg {
            if gated && j < 57 { continue; }   // ideal gated strobes: the 57 CPU registers do not capture in a wait tick
            if !wtaps.is_empty() && j < 57 && !rs {
                // strobe gate cores: register j is written only if the gate core of its strobe level (16 or T) passes
                let wt = if ph.cap_levels[j] == 16 { wtaps[0] } else { wtaps[1] };
                if v[wt] & 1 == 0 { continue; }
            }
            state[j] = v[ph.capture[j][0]] & 1;
        }
    };
    tick(&mut v, &mut state, &mut m, true, &mut used);
    while real_cnt.get() < p.ticks {
        tick(&mut v, &mut state, &mut m, false, &mut used);
    }
    if hold_tap.is_some() {
        println!("  netlist MDR: {} ticks + {} wait ticks = {} ({:.1} % more)", p.ticks, wait_cnt.get(), p.ticks + wait_cnt.get(), 100.0 * wait_cnt.get() as f64 / p.ticks as f64);
    }
    if !mdr_mode.is_empty() {
        println!("  MDR mode {}: {} ticks + {} wait ticks = {} ({:.1} % more)", mdr_mode, p.ticks, waits, p.ticks + waits, 100.0 * waits as f64 / p.ticks as f64);
    }
    if probe {
        let mut t = String::new();
        for (i, x) in st_stat.iter().enumerate() { if x.0 > 0 { t += &format!(" st{}:{}/{}", i, x.1, x.0); } }
        println!("  by st (used/ticks):{}", t);
        if let Ok(f) = std::env::var("NS_SIRDUMP") { let mut o = String::new(); for ((a, b), x) in &sir { o += &format!("{} {} {} {}\n", a, b, x.0, x.1); } std::fs::write(f, o).unwrap(); }
        println!("  read data used in {} of {} ticks ({:.1} %)", used, p.ticks, 100.0 * used as f64 / p.ticks as f64);
    }
    if let Some(a) = an.as_ref() {
        a.report();
    }
    let ok_ram = m.ram == p.fram;
    let ok_arm = m.arm == p.arm;
    let (ok_tape, tape_msg) = match &m.tape {
        Some(t) => { let ne = t.errors.borrow().len(); (t.dst == p.tapedst && ne == 0, format!(" tape: {} rows read, {} punched, {}, {} protocol errors", t.spos, t.dst.len(), if t.dst == p.tapedst { "equal to the reference" } else { "DIFFERENT" }, ne)) }
        None => (true, String::new()),
    };
    (p.ticks, ok_ram && ok_arm && ok_tape, format!("ram {} arm {} ({} writes){}", if ok_ram { "equal" } else { "DIFFERENT" }, if ok_arm { "equal" } else { "DIFFERENT" }, m.arm.len(), tape_msg))
}

fn main() {
    if std::env::args().nth(1).as_deref() == Some("inhtest") {
        analog::inhtest(analog::parse_mode());
        return;
    }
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
            let mut mc = if std::env::var("NS_MEMCORES").is_ok() { Some(MemCores::new(&args)) } else { None };
            if let (Some(mc), Ok(t)) = (mc.as_ref(), std::env::var("NS_MEMTEST")) {
                let p = load_prog(args.iter().find(|x| x.ends_with(".prog.txt")).unwrap());
                let mut mm = Machine { ram: p.ram.clone(), rom: p.rom.clone(), arm: vec![], tape: None };
                let _ = t;
                let mut bad = 0;
                for a in (0..0x3000usize).filter(|a| *a < 256 || *a >= 0x1000) {
                    mm.ram[a.min(255)] = mm.ram[a.min(255)];
                    let e = if a < 256 { mm.ram[a] } else { mm.peek(a) };
                    let g = mc.read(a, 0, &mm);
                    if e != g { bad += 1; if bad < 6 { println!("read {a:#x}: expected {e:#x} got {g:#x}"); } }
                }
                let o = mc.decode(0x1000, 0);
                for (n, v) in &o { println!("  {n}: {} ones, first {:?}", v.iter().filter(|&&x| x != 0).count(), v.iter().position(|&x| x != 0)); }
                println!("memtest: {bad} bad reads");
            }
            let (n1, e1) = inject(&mut b.ph, 0);
            if let Some(mc) = mc.as_mut() {
                let (n2, e2) = inject(&mut mc.sel.ph, 1);
                let (n3, e3) = inject(&mut mc.out.ph, 2);
                println!("memory logic: {} select cores ({} stuck), {} read-out cores ({} stuck), expected {:.2}", mc.sel.ph.cores.len(), n2, mc.out.ph.cores.len(), n3, e2 + e3);
                let _ = (e2, e3);
            }
            if n1 + 1 > 0 && (std::env::var("NS_FAULT").is_ok() || std::env::var("NS_X").is_ok()) {
                println!("fault injection: {n1} of {} CPU cores stuck (expected {e1:.2}, no-fault chance {:.0}%)", b.ph.cores.len(), 100.0 * (-e1).exp());
            }
            if cmd == "run" {
                for pth in &args[4..] {
                    if pth.contains('=') {
                        continue;
                    }
                    let p = load_prog(pth);
                    let t0 = std::time::Instant::now();
                    let (ticks, ok, msg) = run_prog(&b, &ifc, &p, mc.as_ref());
                    println!("{pth}: {ticks} ticks, {} ({:.1}s) -> {}", msg, t0.elapsed().as_secs_f64(), if ok { "PASS" } else { "FAIL" });
                }
            }
        }
        "comb" => {
            // purely combinational block: map, legalise, report cores and the level of each output group (inputs arrive at level 0,
            // or at the levels given in NS_ARR as "name=level,..." for named buses)
            let nl = &args[2];
            let ifc = read_iface(&args[3]);
            let k: usize = arg(&args, "k", 4);
            let w: f64 = arg(&args, "w", 8.0);
            let lib = mapper::build_lib(12);
            let mut roots: Vec<usize> = ifc.outs.values().flatten().cloned().collect();
            roots.sort();
            roots.dedup();
            let net = mapper::load(nl, &roots);
            let mut lv = vec![0usize; net.nsrc];
            if let Ok(spec) = std::env::var("NS_ARR") {
                for kv in spec.split(',') {
                    let (name, v) = kv.split_once('=').unwrap();
                    for &i in &ifc.buses[name] {
                        lv[i] = v.parse().unwrap();
                    }
                }
            }
            let arr: Vec<f64> = (0..net.total).map(|i| if i < net.nsrc { lv[i] as f64 } else { 0.0 }).collect();
            let pen = vec![0.0; net.total];
            let m = mapper::map_logic(&net, &lib, k, w, true, &arr, &pen);
            let taps: Vec<(usize, bool)> = roots.iter().map(|&x| (x, false)).collect();
            let ph = phys::build(&net, &m, &lv, &taps);
            let s = &ph.stats;
            println!("{} cores = gates {} + NOT {} + ONE {} + delay chain {} + fan-out copies {}", s.total, s.gates, s.nots, s.ones, s.chain, s.extra);
            let mut names: Vec<_> = ifc.outs.keys().cloned().collect();
            names.sort();
            for n in names {
                let ls: Vec<usize> = ifc.outs[&n].iter().map(|&a| ph.cores[ph.taps.iter().find(|t| t.0 == a).unwrap().1].level).collect();
                println!("  out {n}: {} wires, level min {} max {}", ls.len(), ls.iter().min().unwrap(), ls.iter().max().unwrap());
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
