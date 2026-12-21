//! Native technology mapping of a NAND/DFF netlist onto inhibit/OR cores.
//!
//! Library: every function of up to 4 leaf variables, with the cheapest tree of 2-input cores
//! inh(a,b) = a and not b, or(a,b), over leaf literals x (free) and not x (a NOT core, cost 1 here,
//! shared per signal when the netlist is built). Cut enumeration + area-flow / depth selection, then
//! the chosen cones are expanded into a flat core netlist, checked against the NAND netlist on random
//! vectors, and balanced exactly as in netcount.rs (delay chains shared per source, fan-out 2).
//! Costs are in half cores: gate 2, negative literal 1, positive literal 0.
use std::collections::HashMap;

const VAR: [u16; 4] = [0xAAAA, 0xCCCC, 0xF0F0, 0xFF00];
const INF: u32 = 1_000_000;

struct Lib {
    cost: Vec<u32>,
    depth: Vec<u32>,
    how: Vec<(u8, u16, u16)>, // (0, var, neg) literal; (1, a, b) a & !b; (2, a, b) a | b
}

fn build_lib(maxc: u32) -> Lib {
    let mut cost = vec![INF; 65536];
    let mut depth = vec![0u32; 65536];
    let mut how = vec![(9u8, 0u16, 0u16); 65536];
    let mut levels: Vec<Vec<u16>> = vec![vec![]; maxc as usize + 1];
    for i in 0..4 {
        cost[VAR[i] as usize] = 0;
        how[VAR[i] as usize] = (0, i as u16, 0);
        levels[0].push(VAR[i]);
        let n = !VAR[i];
        cost[n as usize] = 1;
        depth[n as usize] = 1;
        how[n as usize] = (0, i as u16, 1);
        levels[1].push(n);
    }
    for c in 2..=maxc {
        let target = c - 2;
        let mut fresh: Vec<u16> = vec![];
        for ca in 0..=target {
            let cb = target - ca;
            if cb < ca {
                continue;
            }
            // snapshot sizes: operands come from strictly cheaper levels
            for ia in 0..levels[ca as usize].len() {
                let a = levels[ca as usize][ia];
                for ib in 0..levels[cb as usize].len() {
                    let b = levels[cb as usize][ib];
                    let d = 1 + depth[a as usize].max(depth[b as usize]);
                    for (op, v) in [(1u8, a & !b), (1u8, b & !a), (2u8, a | b)] {
                        if v == 0 || v == 0xFFFF {
                            continue;
                        }
                        let (x, y) = if op == 1 && v == (b & !a) && v != (a & !b) { (b, a) } else { (a, b) };
                        if cost[v as usize] == INF {
                            cost[v as usize] = c;
                            depth[v as usize] = d;
                            how[v as usize] = (op, x, y);
                            fresh.push(v);
                        } else if cost[v as usize] == c && d < depth[v as usize] {
                            depth[v as usize] = d;
                            how[v as usize] = (op, x, y);
                        }
                    }
                }
            }
        }
        levels[c as usize] = fresh;
    }
    Lib { cost, depth, how }
}

impl Lib {
    /// cost of implementing a node whose function is tt (a bare negative literal needs a NOT core)
    fn root(&self, tt: u16) -> u32 {
        let c = self.cost[tt as usize];
        if c == INF {
            return INF;
        }
        if self.how[tt as usize].0 == 0 && self.how[tt as usize].2 == 1 {
            2
        } else {
            c
        }
    }
}

#[derive(Clone)]
struct Cut {
    leaves: Vec<usize>,
    tt: u16,
}

fn merge(ca: &Cut, cb: Option<&Cut>, kmax: usize) -> Option<Cut> {
    let mut leaves = ca.leaves.clone();
    if let Some(b) = cb {
        for &l in &b.leaves {
            if !leaves.contains(&l) {
                leaves.push(l);
            }
        }
    }
    leaves.sort();
    if leaves.len() > kmax {
        return None;
    }
    let idx = |c: &Cut, m: usize| -> u16 {
        let mut i = 0usize;
        for (p, l) in c.leaves.iter().enumerate() {
            let pos = leaves.iter().position(|x| x == l).unwrap();
            i |= ((m >> pos) & 1) << p;
        }
        (c.tt >> i) & 1
    };
    let mut tt = 0u16;
    for m in 0..16usize {
        let va = idx(ca, m);
        let r = match cb {
            Some(b) => 1 ^ (va & idx(b, m)),
            None => 1 ^ va,
        };
        tt |= r << m;
    }
    Some(Cut { leaves, tt })
}

#[derive(Clone, Copy, PartialEq, Debug)]
enum K {
    Src,
    Not,
    Inh,
    Or,
}

struct Core {
    k: K,
    a: usize,
    b: usize,
}

pub struct Result {
    pub gates: usize,
    pub nots: usize,
    pub delay: usize,
    pub buffers: usize,
    pub ones: usize,
    pub t: usize,
    pub tmax: usize,
    pub d_src: usize,
    pub d_int: usize,
    pub pad: usize,
    pub n_inh: usize,
    pub n_or: usize,
    pub src_len: Vec<usize>,
    pub sink_pad: Vec<(usize, usize)>,
    pub int_hist: Vec<usize>,
}

impl Result {
    pub fn total(&self) -> usize {
        self.gates + self.nots + self.delay + self.buffers + self.ones
    }
}

struct Net {
    nsrc: usize,
    first: usize,
    total: usize,
    gates: Vec<(usize, usize)>, // per node >= first: (a, b)
    dff_d: Vec<usize>,
    nin: usize,
    sinks: Vec<usize>,
    fo: Vec<usize>,
}

fn load(path: &str) -> Net {
    let text = std::fs::read_to_string(path).expect("netlist");
    let (mut nin, mut ndff) = (0usize, 0usize);
    let mut dff_d: Vec<usize> = vec![];
    let mut raw: Vec<(usize, usize, usize)> = vec![];
    for line in text.lines() {
        let t: Vec<&str> = line.split_whitespace().collect();
        if t.len() == 2 && t[0] == "in" {
            nin = t[1].parse().unwrap();
        } else if t.len() == 2 && t[0] == "dff" {
            ndff = t[1].parse().unwrap();
        } else if t.len() == 3 && t[1] == "<=" {
            dff_d.push(t[2][1..].parse().unwrap());
        } else if t.len() == 5 && t[2] == "NAND" {
            raw.push((t[0][1..].parse().unwrap(), t[3][1..].parse().unwrap(), t[4][1..].parse().unwrap()));
        }
    }
    let nsrc = nin + ndff;
    let first = raw.iter().map(|g| g.0).min().unwrap();
    assert_eq!(first, nsrc);
    let total = raw.iter().map(|g| g.0).max().unwrap() + 1;
    let mut gates = vec![(0usize, 0usize); total];
    for &(w, a, b) in &raw {
        gates[w] = (a, b);
    }
    let mut fo = vec![0usize; total];
    for w in first..total {
        let (a, b) = gates[w];
        fo[a] += 1;
        if b != a {
            fo[b] += 1;
        }
    }
    for &d in &dff_d {
        fo[d] += 1;
    }
    let mut sinks = dff_d.clone();
    for w in first..total {
        if fo[w] == 0 {
            sinks.push(w);
        }
    }
    sinks.sort();
    sinks.dedup();
    Net { nsrc, first, total, gates, dff_d, nin, sinks, fo }
}

fn map(net: &Net, lib: &Lib, kmax: usize, w: f64, verify: bool) -> Result {
    let total = net.total;
    let mut cuts: Vec<Vec<Cut>> = vec![vec![]; total];
    let mut af = vec![0.0f64; total];
    let mut arr = vec![0.0f64; total];
    let mut best: Vec<Option<Cut>> = vec![None; total];
    for n in 0..net.nsrc {
        cuts[n].push(Cut { leaves: vec![n], tt: VAR[0] });
    }
    let fof = |n: usize| (net.fo[n].max(1)) as f64;
    for n in net.first..total {
        let (a, b) = net.gates[n];
        let mut cand: Vec<Cut> = vec![];
        if a == b {
            for ca in &cuts[a] {
                if let Some(c) = merge(ca, None, kmax) {
                    cand.push(c);
                }
            }
        } else {
            for ca in &cuts[a] {
                for cb in &cuts[b] {
                    if let Some(c) = merge(ca, Some(cb), kmax) {
                        cand.push(c);
                    }
                }
            }
        }
        // dedupe by leaves
        let mut seen: HashMap<Vec<usize>, usize> = HashMap::new();
        let mut uniq: Vec<Cut> = vec![];
        for c in cand {
            if lib.root(c.tt) >= INF {
                continue;
            }
            if let Some(&i) = seen.get(&c.leaves) {
                if lib.root(c.tt) < lib.root(uniq[i].tt) {
                    uniq[i] = c;
                }
            } else {
                seen.insert(c.leaves.clone(), uniq.len());
                uniq.push(c);
            }
        }
        let score = |c: &Cut| -> (f64, f64, f64) {
            let area = lib.root(c.tt) as f64 / 2.0 + c.leaves.iter().map(|&l| af[l] / fof(l)).sum::<f64>();
            let ar = lib.depth[c.tt as usize] as f64 + c.leaves.iter().map(|&l| arr[l]).fold(0.0, f64::max);
            (area + w * ar, area, ar)
        };
        uniq.sort_by(|x, y| score(x).0.partial_cmp(&score(y).0).unwrap());
        assert!(!uniq.is_empty(), "no feasible cut at {n}");
        let bc = uniq[0].clone();
        let (_, ar_area, ar_arr) = score(&bc);
        af[n] = ar_area;
        arr[n] = ar_arr;
        best[n] = Some(bc);
        uniq.truncate(std::env::var("NATIVE_CUTS").ok().and_then(|v| v.parse().ok()).unwrap_or(10));
        let mut keep = uniq;
        keep.push(Cut { leaves: vec![n], tt: VAR[0] });
        cuts[n] = keep;
    }
    // required nodes
    let mut req = vec![false; total];
    let mut stack: Vec<usize> = net.sinks.clone();
    while let Some(n) = stack.pop() {
        if n < net.first || req[n] {
            continue;
        }
        req[n] = true;
        for &l in &best[n].as_ref().unwrap().leaves {
            stack.push(l);
        }
    }
    // flatten
    let mut cores: Vec<Core> = (0..net.nsrc).map(|_| Core { k: K::Src, a: 0, b: 0 }).collect();
    let mut hash: HashMap<(u8, usize, usize), usize> = HashMap::new();
    let mut cid: Vec<usize> = (0..total).collect();
    fn mk(cores: &mut Vec<Core>, hash: &mut HashMap<(u8, usize, usize), usize>, k: K, a: usize, b: usize) -> usize {
        let key = (k as u8, a, b);
        if let Some(&i) = hash.get(&key) {
            return i;
        }
        cores.push(Core { k, a, b });
        hash.insert(key, cores.len() - 1);
        cores.len() - 1
    }
    fn emit(lib: &Lib, tt: u16, leaf: &[usize], cores: &mut Vec<Core>, hash: &mut HashMap<(u8, usize, usize), usize>) -> usize {
        let (op, x, y) = lib.how[tt as usize];
        match op {
            0 => {
                let l = leaf[x as usize];
                if y == 1 {
                    mk(cores, hash, K::Not, l, l)
                } else {
                    l
                }
            }
            1 => {
                let a = emit(lib, x, leaf, cores, hash);
                let b = emit(lib, y, leaf, cores, hash);
                mk(cores, hash, K::Inh, a, b)
            }
            _ => {
                let a = emit(lib, x, leaf, cores, hash);
                let b = emit(lib, y, leaf, cores, hash);
                mk(cores, hash, K::Or, a.min(b), a.max(b))
            }
        }
    }
    for n in net.first..total {
        if !req[n] {
            continue;
        }
        let c = best[n].as_ref().unwrap();
        let leaf: Vec<usize> = c.leaves.iter().map(|&l| cid[l]).collect();
        cid[n] = emit(lib, c.tt, &leaf, &mut cores, &mut hash);
    }
    // verify against the NAND netlist
    if verify {
        let mut seed = 0x1234_5678_9abc_def1u64;
        let mut rnd = || {
            seed ^= seed << 13;
            seed ^= seed >> 7;
            seed ^= seed << 17;
            seed
        };
        for _ in 0..200 {
            let mut v = vec![0u64; total];
            for s in 0..net.nsrc {
                v[s] = rnd();
            }
            for n in net.first..total {
                let (a, b) = net.gates[n];
                v[n] = !(v[a] & v[b]);
            }
            let mut cv = vec![0u64; cores.len()];
            for (i, c) in cores.iter().enumerate() {
                cv[i] = match c.k {
                    K::Src => v[i],
                    K::Not => !cv[c.a],
                    K::Inh => cv[c.a] & !cv[c.b],
                    K::Or => cv[c.a] | cv[c.b],
                };
            }
            for &s in &net.sinks {
                assert_eq!(v[s], cv[cid[s]], "mismatch at sink w{s}");
            }
        }
    }
    // levels and counts
    let nc = cores.len();
    let mut level = vec![0usize; nc];
    let (mut gates, mut nots) = (0usize, 0usize);
    let (mut n_inh, mut n_or) = (0usize, 0usize);
    for i in net.nsrc..nc {
        let c = &cores[i];
        match c.k {
            K::Not => {
                nots += 1;
                level[i] = level[c.a] + 1;
            }
            _ => {
                gates += 1;
                if c.k == K::Inh { n_inh += 1 } else { n_or += 1 }
                level[i] = level[c.a].max(level[c.b]) + 1;
            }
        }
    }
    let mut sink_cores: Vec<usize> = net.sinks.iter().map(|&s| cid[s]).collect();
    sink_cores.sort();
    let tmax = sink_cores.iter().map(|&s| level[s]).max().unwrap();
    let t = tmax + tmax % 2;
    let mut taps: Vec<Vec<usize>> = vec![vec![]; nc];
    for i in net.nsrc..nc {
        let c = &cores[i];
        let need = level[i] - 1;
        taps[c.a].push(need - level[c.a]);
        if c.k != K::Not {
            taps[c.b].push(need - level[c.b]);
        }
    }
    let ring = std::env::var("NATIVE_RING").is_ok();
    if std::env::var("NATIVE_NOPAD").is_err() {
        let mut is_dff = vec![false; total];
        let mut need_w = vec![0usize; nc];
        if ring {
            for (j, &d) in net.dff_d.iter().enumerate() {
                is_dff[d] = true;
                let src = net.nin + j;
                let lastread = taps[src].iter().cloned().max().unwrap_or(0);
                let c = cid[d];
                need_w[c] = need_w[c].max(lastread + std::env::var("NATIVE_RING").ok().and_then(|v| v.parse::<usize>().ok()).unwrap_or(0));
            }
        }
        for &s in &net.sinks {
            let c = cid[s];
            let target = if ring && is_dff[s] { need_w[c].min(t) } else { t };
            if target > level[c] {
                taps[c].push(target - level[c]);
            }
        }
    }
    let (mut delay, mut buffers) = (0usize, 0usize);
    let (mut d_src, mut d_int) = (0usize, 0usize);
    let mut src_len = vec![0usize; net.nsrc];
    let mut int_hist = vec![0usize; 8];
    let pad: usize = net.sinks.iter().map(|&s| t - level[cid[s]]).sum();
    for s in 0..nc {
        if taps[s].is_empty() {
            continue;
        }
        let smax = *taps[s].iter().max().unwrap();
        delay += smax;
        if s < net.nsrc {
            d_src += smax;
            src_len[s] = smax;
        } else {
            d_int += smax;
            int_hist[(smax / 2).min(7)] += smax;
        }
        for k in 0..=smax {
            let n_k = taps[s].iter().filter(|&&x| x == k).count();
            let fo = n_k + usize::from(k < smax);
            if fo > 2 {
                buffers += fo - 2;
            }
        }
    }
    Result { gates, nots, delay, buffers, ones: (nots + 1) / 2, t, tmax, d_src, d_int, pad, n_inh, n_or, src_len, sink_pad: net.sinks.iter().map(|&s| (s, t - level[cid[s]])).collect(), int_hist }
}

pub fn run(path: &str) {
    let net = load(path);
    let maxc: u32 = std::env::args().nth(4).and_then(|s| s.parse().ok()).unwrap_or(12);
    let t0 = std::time::Instant::now();
    let lib = build_lib(maxc);
    let known = lib.cost.iter().filter(|&&c| c < INF).count();
    println!("library: {known} of 65536 four-variable functions with cost <= {} half-cores, built in {:.1}s", maxc, t0.elapsed().as_secs_f64());
    println!("netlist {path}: {} sources, {} NAND gates, {} sinks", net.nsrc, net.total - net.first, net.sinks.len());
    println!("{:>2} {:>5} | {:>6} {:>5} {:>6} {:>6} {:>5} {:>7} | {:>3} {:>4}", "k", "w", "gates", "NOTs", "delay", "buffer", "ONE", "total", "T", "path");
    let mut best: Option<(usize, usize, f64, Result)> = None;
    for k in [2usize, 3, 4] {
        for w in [0.0, 0.5, 1.0, 2.0, 3.0, 4.0, 6.0, 8.0, 10.0, 14.0, 20.0, 40.0] {
            let r = map(&net, &lib, k, w, true);
            println!("{k:>2} {w:>5.1} | {:>6} {:>5} {:>6} {:>6} {:>5} {:>7} | {:>3} {:>4}", r.gates, r.nots, r.delay, r.buffers, r.ones, r.total(), r.t, r.tmax);
            if best.as_ref().map_or(true, |b| r.total() < b.3.total()) {
                best = Some((k, 0, w, r));
            }
        }
    }
    let b = best.unwrap();
    if std::env::var("NATIVE_WIND").is_ok() {
        let r = &b.3;
        let (n0, n1, n2, ni) = (29usize, 31usize, 6usize, 8usize);
        let inh = r.n_inh + r.nots;
        let rows = [
            ("inhibit and NOT cores", inh, 4usize, n0 + n1 + n2 + ni),
            ("OR cores", r.n_or, 4, n0 + n1 + 2 * n2),
            ("delay and buffer cores", r.delay + r.buffers, 3, n0 + n1 + n2),
            ("constant-ONE cores", r.ones, 2, n0 + n1),
        ];
        let (mut tc, mut tw, mut tt) = (0, 0, 0);
        println!("winding count (N0={n0} clock, N1={n1} output, N2={n2} input, Ni={ni} inhibit):");
        for (name, n, w, t) in rows {
            println!("  {name:<24} {n:>6} cores x {w} windings, {t} turns each = {} turns", n * t);
            tc += n; tw += n * w; tt += n * t;
        }
        println!("  total {tc} cores, {tw} windings, {tt} turns");
    }
    println!("best config: delay cores on chains from the {} sources {}, from internal cores {}; sum of sink padding (t - level) {}", net.nsrc, b.3.d_src, b.3.d_int, b.3.pad);
    if std::env::var("NATIVE_DETAIL").is_ok() {
        println!("delay cores on chains from each source (source index: length):");
        let mut v: Vec<(usize, usize)> = b.3.src_len.iter().cloned().enumerate().filter(|x| x.1 > 0).collect();
        v.sort_by(|a, c| c.1.cmp(&a.1));
        for (i, l) in v.iter().take(40) { println!("  src {i}: {l}"); }
        println!("sink padding (t - level) by sink index:");
        for (i, l) in &b.3.sink_pad { if *l > 0 { println!("  sink w{i}: {l}"); } }
        println!("internal delay cores by chain length (bins of 2): {:?}", b.3.int_hist);
    }
    println!("best: k={} w={} total {} cores, T = {} phases (verified on 12,800 random vectors)", b.0, b.2, b.3.total(), b.3.t);
}
