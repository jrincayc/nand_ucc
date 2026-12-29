//! Explicit physical core netlist: every core has at most two loops out, every input arrives exactly one level
//! before the core is read, delay chains and fan-out trees are real cores, constant-ONE cores feed the NOTs.
//!
//! Timing model: a tick is T levels (T even). Register outputs and `Src` cores sit at their base level, a core at
//! level L is read in step L, its inputs sit at level L-1. A value needed `j` levels later than it is produced is
//! carried by a fan-out tree of delay cores: layer j holds at most 2^j copies (each core drives two loops), and the
//! tree is as small as the demands allow. A consumer that would need a wider layer than that is moved one level
//! later (its whole cone follows), which is the real cost of the fan-out <= 2 rule.
use crate::mapper::{Mapped, Net, K};

#[derive(Clone, Copy, PartialEq, Debug)]
pub enum PK {
    Src,
    One,
    Inh, // a and not b (a NOT is Inh(One, x))
    Or,
    Dly,
}

#[derive(Clone, Copy, Debug)]
pub struct PCore {
    pub k: PK,
    pub a: usize,
    pub b: usize,
    pub level: usize,
    pub is_not: bool,
}

#[derive(Default, Debug, Clone)]
pub struct Stats {
    pub gates: usize,
    pub nots: usize,
    pub ones: usize,
    pub chain: usize,   // delay cores a single chain per source would need
    pub extra: usize,   // additional copies for fan-out
    pub total: usize,
    pub bumps: usize,   // consumer moves needed for fan-out legality
    pub iters: usize,
}

pub struct Phys {
    pub cores: Vec<PCore>,
    pub t: usize,
    pub nsrc: usize,
    pub capture: Vec<Vec<usize>>,   // per register: the cores latched at the end of the tick (one per register copy)
    pub copies: Vec<Vec<usize>>,    // per source: its cores (replicas)
    pub taps: Vec<(usize, usize)>,  // (nand wire, core) for the requested outputs
    pub node: Vec<usize>,           // logic core -> physical core
    pub cid: Vec<usize>,            // nand wire -> logic core
    pub ext_users: Vec<u8>,
    pub cap_levels: Vec<usize>,     // level at which each register is written (strobe level)
    pub fanout: Vec<usize>,         // per logic core: number of loops it must feed (consumers and sinks)
    pub stats: Stats,
    pub stuck: Vec<u8>,             // fault injection: 0 none, 1 output stuck at 0, 2 stuck at 1
}

fn cap_level(l: usize, t: usize, q: usize) -> usize {
    if q >= t { t } else { (((l + q - 1) / q) * q).max(q).min(t) }
}

fn ceil2(x: usize) -> usize {
    (x + 1) / 2
}

/// c[j]: copies needed in layer j for the demand counts n (n[j] = consumers at offset j).
fn layers(n: &[usize]) -> Vec<usize> {
    let smax = n.len() - 1;
    let mut c = vec![0usize; n.len()];
    c[smax] = ceil2(n[smax]).max(1);
    for j in (0..smax).rev() {
        c[j] = ceil2(n[j] + c[j + 1]).max(1);
    }
    c
}

pub fn build(net: &Net, m: &Mapped, src_lvl: &[usize], taps_req: &[(usize, bool)]) -> Phys {
    let nc = m.cores.len();
    let nsrc = net.nsrc;
    let mut minlvl = vec![0usize; nc];
    let mut tmin = 0usize;
    let repl_on = std::env::var("NS_NOREPL").is_err();
    let clone_cap: usize = std::env::var("NS_CLONE").ok().and_then(|v| v.parse().ok()).unwrap_or(8);
    let mut repl = vec![1usize; nc];
    let mut stats = Stats::default();
    // NS_CELL=k: the register is a stored cell (REGISTER.md / rung 1: write core + O,R,Q): its write takes k extra levels after the
    // capture core, so the strobe is k levels before T and T grows by k.
    let cell: usize = std::env::var("NS_CELL").ok().and_then(|v| v.parse().ok()).unwrap_or(0);
    let quant: usize = std::env::var("NS_QUANT").ok().and_then(|v| v.parse().ok()).unwrap_or(16);
    // NS_RESTORE=1: the output of every inhibit/NOT core must pass through a delay core (a restoring stage) before
    // it is used, because an inhibit output can be weak (netlist_sim/ANALOG.md); consumers, registers and taps move one level later.
    // 1: every use; 2: only uses by inhibit/NOT cores; 3: only uses as an inhibit input (b of an inhibit, the input of a NOT)
    let restore: usize = std::env::var("NS_RESTORE").ok().and_then(|v| v.parse().ok()).unwrap_or(0);
    let bump = |i: usize| -> usize { if restore == 1 && matches!(m.cores[i].k, K::Inh | K::Not) { 1 } else { 0 } };
    // bump for input x of consumer c (is_b: the second input of an inhibit)
    let bumpc = |x: usize, c: usize, is_b: bool| -> usize {
        if !matches!(m.cores[x].k, K::Inh | K::Not) { return 0; }
        match restore {
            1 => 1,
            2 => if matches!(m.cores[c].k, K::Inh | K::Not) { 1 } else { 0 },
            3 => if m.cores[c].k == K::Not || (m.cores[c].k == K::Inh && is_b) { 1 } else { 0 },
            _ => 0,
        }
    };
    let (mut lvl, mut t, mut dem);
    loop {
        stats.iters += 1;
        assert!(stats.iters < 20000, "level legalisation did not converge");
        lvl = vec![0usize; nc];
        for i in 0..nc {
            let c = &m.cores[i];
            lvl[i] = match c.k {
                K::Src => src_lvl[i],
                K::Not => (lvl[c.a] + bumpc(c.a, i, false) + 1).max(minlvl[i]),
                _ => ((lvl[c.a] + bumpc(c.a, i, false)).max(lvl[c.b] + bumpc(c.b, i, true)) + 1).max(minlvl[i]),
            };
        }
        let mut tt = tmin;
        for &d in &net.dff_d {
            tt = tt.max(lvl[m.cid[d]] + bump(m.cid[d]) + cell);
        }
        for &(w, pad) in taps_req {
            if pad {
                tt = tt.max(lvl[m.cid[w]] + bump(m.cid[w]));
            }
        }
        t = tt + tt % 2;
        // demands: (offset, consumer logic core or usize::MAX for a sink)
        dem = vec![Vec::<(usize, usize)>::new(); nc];
        for i in nsrc..nc {
            let c = &m.cores[i];
            let need = lvl[i] - 1;
            for _ in 0..repl[i] {
                dem[c.a].push((need - lvl[c.a], i));
                if c.k != K::Not {
                    dem[c.b].push((need - lvl[c.b], i));
                }
            }
        }
        for (j, &d) in net.dff_d.iter().enumerate() {
            let x = m.cid[d];
            let tg = cap_level(lvl[x] + bump(x), t - cell, quant);
            for _ in 0..repl[net.nin + j] {
                dem[x].push((tg - lvl[x], usize::MAX));
            }
        }
        for &(w, pad) in taps_req {
            let x = m.cid[w];
            dem[x].push((if pad { t - lvl[x] } else { bump(x) }, usize::MAX));
        }
        // legality: layer j can hold at most 2^j copies
        let mut changed = false;
        stats.chain = 0;
        stats.extra = 0;
        for x in 0..nc {
            if dem[x].is_empty() {
                continue;
            }
            let smax = dem[x].iter().map(|d| d.0).max().unwrap();
            let mut n = vec![0usize; smax + 1];
            for d in &dem[x] {
                n[d.0] += 1;
            }
            let c = layers(&n);
            if x < nsrc && repl_on {
                if c[0] > repl[x] {
                    repl[x] = c[0];
                    changed = true;
                }
                continue;
            }
            if std::env::var("NS_NOLEGAL").is_ok() {
                stats.chain += smax;
                stats.extra += c.iter().skip(1).map(|&x| x - 1).sum::<usize>();
                continue;
            }
            if let Some(j) = (0..c.len()).find(|&j| c[j] > (clone_cap << j.min(30))) {
                // move the consumers at the lowest offset >= j that has gate consumers one level later
                let mut done = false;
                for off in j..=smax {
                    let gates: Vec<usize> = dem[x].iter().filter(|d| d.0 == off && d.1 != usize::MAX).map(|d| d.1).collect();
                    if !gates.is_empty() {
                        for g in gates {
                            minlvl[g] = minlvl[g].max(lvl[g] + 1);
                            stats.bumps += 1;
                        }
                        done = true;
                        break;
                    }
                }
                if !done {
                    tmin = t + 2;
                }
                changed = true;
            } else if c[0] > repl[x] {
                repl[x] = c[0];
                changed = true;
            }
        }
        if !changed {
            break;
        }
    }
    if std::env::var("NS_NOLEGAL").is_ok() {
        let mut st = stats.clone();
        for c in m.cores.iter() {
            match c.k { K::Not => st.nots += 1, K::Inh | K::Or => st.gates += 1, _ => {} }
        }
        st.ones = (st.nots + 1) / 2;
        st.total = st.gates + st.nots + st.ones + st.chain + st.extra;
        return Phys { cores: vec![], t, nsrc, capture: vec![], copies: vec![], taps: vec![], node: vec![], cid: m.cid.clone(), ext_users: vec![], cap_levels: vec![], fanout: dem.iter().map(|d| d.len()).collect(), stats: st, stuck: vec![] };
    }
    if std::env::var("NS_DETAIL").is_ok() {
        let (mut ds, mut di) = (0usize, 0usize);
        let mut big: Vec<(usize, usize, usize, usize, char)> = vec![];
        for x in 0..nc {
            if dem[x].is_empty() { continue; }
            let smax = dem[x].iter().map(|d| d.0).max().unwrap();
            if x < nsrc { ds += smax } else { di += smax }
            let k = match m.cores[x].k { K::Src => 'S', K::Not => 'N', K::Inh => 'I', K::Or => 'O' };
            big.push((dem[x].len(), x, lvl[x], smax, k));
        }
        big.sort();
        big.reverse();
        let pad: usize = net.dff_d.iter().map(|&d| t - lvl[m.cid[d]]).sum();
        eprintln!("chain length on sources {ds}, on internal cores {di}, register-input padding {pad}, T {t}");
        let mut lh = vec![0usize; t + 2];
        for x in nsrc..nc { lh[lvl[x]] += 1; }
        eprintln!("logic cores per level: {:?}", lh);
        eprintln!("highest fan-out (fanout, core, level, longest delay, kind):");
        for b in big.iter().take(14) { eprintln!("  {:?}", b); }
        let hist = |lo: usize, hi: usize| big.iter().filter(|b| b.1 >= nsrc && b.0 >= lo && b.0 <= hi).count();
        eprintln!("internal cores by fan-out: 1:{} 2:{} 3-4:{} 5-8:{} 9+:{}", hist(1,1), hist(2,2), hist(3,4), hist(5,8), hist(9,999));
    }
    // ---- construct
    let mut cores: Vec<PCore> = vec![];
    let mut node = vec![usize::MAX; nc];
    let mut ext_users: Vec<u8> = vec![];
    let mut free: Vec<Vec<Vec<usize>>> = vec![vec![]; nc]; // per logic core, per layer: list of free output slots (core ids)
    let mut copies: Vec<Vec<usize>> = vec![vec![]; nsrc];
    let mut ones: Vec<usize> = vec![];
    let mut one_free: Vec<usize> = vec![];
    let mut push = |cores: &mut Vec<PCore>, c: PCore| -> usize {
        cores.push(c);
        ext_users.push(0);
        cores.len() - 1
    };
    fn take(free: &mut Vec<Vec<usize>>, off: usize) -> usize {
        free[off].pop().expect("no free fan-out slot")
    }
    for i in 0..nc {
        let c = m.cores[i];
        let (smax, cj) = if dem[i].is_empty() {
            (0, vec![1usize])
        } else {
            let smax = dem[i].iter().map(|d| d.0).max().unwrap();
            let mut n = vec![0usize; smax + 1];
            for d in &dem[i] {
                n[d.0] += 1;
            }
            (smax, layers(&n))
        };
        let c0 = if i < nsrc && !repl_on { 1 } else { repl[i].max(cj[0]) };
        let mut reps = vec![];
        for _ in 0..c0 {
            let id = match c.k {
                K::Src => push(&mut cores, PCore { k: PK::Src, a: 0, b: 0, level: lvl[i], is_not: false }),
                K::Not => {
                    let x = take(&mut free[c.a], lvl[i] - 1 - lvl[c.a]);
                    if one_free.is_empty() {
                        let o = push(&mut cores, PCore { k: PK::One, a: 0, b: 0, level: lvl[i] - 1, is_not: false });
                        ones.push(o);
                        one_free.push(o);
                        one_free.push(o);
                    }
                    let o = one_free.pop().unwrap();
                    push(&mut cores, PCore { k: PK::Inh, a: o, b: x, level: lvl[i], is_not: true })
                }
                K::Inh | K::Or => {
                    let a = take(&mut free[c.a], lvl[i] - 1 - lvl[c.a]);
                    let b = take(&mut free[c.b], lvl[i] - 1 - lvl[c.b]);
                    push(&mut cores, PCore { k: if c.k == K::Inh { PK::Inh } else { PK::Or }, a, b, level: lvl[i], is_not: false })
                }
            };
            reps.push(id);
        }
        node[i] = reps[0];
        if dem[i].is_empty() {
            if i < nsrc {
                copies[i] = reps;
            }
            continue;
        }
        assert!(cj[0] <= c0);
        let mut fr: Vec<Vec<usize>> = vec![vec![]; smax + 1];
        stats.extra += c0 - 1;
        for &r in &reps {
            fr[0].push(r);
            fr[0].push(r);
        }
        if i < nsrc {
            copies[i] = reps;
        }
        for j in 1..=smax {
            for _ in 0..cj[j] {
                let parent = fr[j - 1].pop().expect("fan-out tree slot");
                let d = push(&mut cores, PCore { k: PK::Dly, a: parent, b: parent, level: lvl[i] + j, is_not: false });
                fr[j].push(d);
                fr[j].push(d);
                stats.extra += 0;
            }
            stats.chain += 1;
            stats.extra += cj[j] - 1;
        }
        free[i] = fr;
    }
    let mut capture = vec![];
    let mut cap_levels: Vec<usize> = vec![];
    for (j, &d) in net.dff_d.iter().enumerate() {
        let x = m.cid[d];
        let off = cap_level(lvl[x] + bump(x), t - cell, quant) - lvl[x];
        cap_levels.push(cap_level(lvl[x], t - cell, quant));
        let mut v = vec![];
        for _ in 0..repl[net.nin + j] {
            let c = take(&mut free[x], off);
            ext_users[c] += 1;
            v.push(c);
        }
        capture.push(v);
    }
    let mut taps = vec![];
    for &(w, pad) in taps_req {
        let x = m.cid[w];
        let off = if pad { t - lvl[x] } else { bump(x) };
        let c = take(&mut free[x], off);
        ext_users[c] += 1;
        taps.push((w, c));
    }
    for c in &cores {
        match c.k {
            PK::Inh if c.is_not => stats.nots += 1,
            PK::Inh | PK::Or => stats.gates += 1,
            _ => {}
        }
    }
    stats.ones = ones.len();
    stats.total = stats.gates + stats.nots + stats.ones + stats.chain + stats.extra;
    Phys { cores, t, nsrc, capture, copies, taps, node, cid: m.cid.clone(), ext_users, cap_levels, fanout: dem.iter().map(|d| d.len()).collect(), stats, stuck: vec![] }
}

impl Phys {
    /// Structural check: inputs one level below, at most two loops out of every core.
    pub fn check(&self) -> Result<(), String> {
        let mut users = vec![0usize; self.cores.len()];
        for (i, c) in self.cores.iter().enumerate() {
            match c.k {
                PK::Src | PK::One => {}
                PK::Dly => {
                    users[c.a] += 1;
                    if self.cores[c.a].level + 1 != c.level {
                        return Err(format!("delay core {i} level {} input level {}", c.level, self.cores[c.a].level));
                    }
                }
                PK::Inh | PK::Or => {
                    for (inp, is_one) in [(c.a, c.is_not), (c.b, false)] {
                        users[inp] += 1;
                        if !is_one && self.cores[inp].level + 1 != c.level {
                            return Err(format!("core {i} level {} input {inp} level {}", c.level, self.cores[inp].level));
                        }
                    }
                }
            }
        }
        for i in 0..self.cores.len() {
            let u = users[i] + self.ext_users[i] as usize;
            if u > 2 {
                return Err(format!("core {i} ({:?}) drives {u} loops", self.cores[i].k));
            }
        }
        Ok(())
    }

    /// One evaluation of the whole network on 64 lanes. `v` holds the Src values on entry.
    pub fn eval(&self, v: &mut [u64]) {
        for (i, c) in self.cores.iter().enumerate() {
            match c.k {
                PK::Src => {}
                PK::One => v[i] = !0,
                PK::Dly => v[i] = v[c.a],
                PK::Inh => v[i] = v[c.a] & !v[c.b],
                PK::Or => v[i] = v[c.a] | v[c.b],
            }
            if !self.stuck.is_empty() && self.stuck[i] != 0 && !matches!(c.k, PK::Src) {
                v[i] = if self.stuck[i] == 1 { 0 } else { !0 };
            }
        }
    }
}
