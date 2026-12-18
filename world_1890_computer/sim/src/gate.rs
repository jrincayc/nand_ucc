//! Clocked circuits on the network solver: chains and an inhibit gate
//! (output = A and not B), with worst-case corners or randomly varied parts.
use super::chain::{Corner, Design};
use super::cuox::{Diode, Disc, NOMINAL};
use super::net::{Core, Net};
use super::{BOOK, MID};

const DT: f64 = 0.05;
const PHASE: f64 = 14.0;

#[derive(Clone, Copy)]
pub enum Parts<'a> {
    Corner(Corner),
    /// Every core, loop and driver drawn uniformly; spreads are the book's
    /// times the multipliers in `Spread`.
    Random(u64, Spread),
    /// Each quantity placed by hand: -1 or +1 end of its spread, in draw order.
    Set(&'a [f64], Spread),
}

#[derive(Clone, Copy)]
pub struct Spread {
    pub flux: f64,
    pub threshold: f64,
    pub gs: f64,
    pub diode: f64, // forward drop
    pub r: f64,
    pub l: f64,
    pub drive: f64,
    pub disc_area: f64, // +- fraction, copper oxide only (not scaled from the book)
    pub disc_knee: f64,
    pub disc_cap: f64,
}

pub const BOOKWIDE: Spread =
    Spread { flux: 1.0, threshold: 1.0, gs: 1.0, diode: 1.0, r: 1.0, l: 1.0, drive: 1.0, disc_area: 0.0, disc_knee: 0.0, disc_cap: 0.0 };

struct Rng(u64);
impl Rng {
    /// Uniform in [-1, 1] (xorshift64*).
    fn unit(&mut self) -> f64 {
        self.0 ^= self.0 >> 12;
        self.0 ^= self.0 << 25;
        self.0 ^= self.0 >> 27;
        let x = self.0.wrapping_mul(0x2545_F491_4F6C_DD1D) >> 11;
        x as f64 / (1u64 << 52) as f64 - 1.0
    }
}

pub struct Circuit {
    pub depth: Vec<usize>,              // clock depth of each core; parity = phase
    pub loops: Vec<Vec<(usize, f64)>>,  // (core, turns)
    pub l: Vec<f64>,                    // nominal inductance per loop
    pub set: Vec<usize>,                // cores written by the clock: constant ONE
    pub inputs: Vec<usize>,             // cores set directly
    pub outputs: Vec<usize>,            // all at the same depth
}

/// A straight chain of `n` cores.
pub fn chain(d: Design, n: usize) -> Circuit {
    Circuit {
        depth: (0..n).collect(),
        loops: (0..n - 1).map(|c| vec![(c, d.n1), (c + 1, d.n2)]).collect(),
        l: vec![d.l; n - 1],
        set: vec![],
        inputs: vec![0],
        outputs: vec![n - 1],
    }
}

/// Two 3-core input chains into one gate core, then 4 more cores.
/// `ni`: reversed turns of the B loop on the gate core; `n1b`: B's output turns.
pub fn inhibit(d: Design, ni: f64, n1b: f64) -> Circuit {
    // cores: a0 a1 a2 (0..3), b0 b1 b2 (3..6), gate (6), tail (7..11)
    let (n1, n2) = (d.n1, d.n2);
    let mut loops = vec![
        vec![(0, n1), (1, n2)],
        vec![(1, n1), (2, n2)],
        vec![(3, n1), (4, n2)],
        vec![(4, n1), (5, n2)],
        vec![(2, n1), (6, n2)],
        vec![(5, n1b), (6, -ni)],
    ];
    loops.extend((6..10).map(|c| vec![(c, n1), (c + 1, n2)]));
    Circuit {
        depth: vec![0, 1, 2, 0, 1, 2, 3, 4, 5, 6, 7],
        l: vec![d.l; loops.len()],
        loops,
        set: vec![],
        inputs: vec![0, 3],
        outputs: vec![10],
    }
}

/// Smallest ONE and largest ZERO at the output over `words` (one bit per input).
/// `logic` gives the expected output. Stops once they are closer than `need`.
pub fn run(
    c: &Circuit,
    d: Design,
    parts: Parts,
    diode: Diode,
    sq: f64,
    words: &[u8],
    logic: fn(u8) -> bool,
    need: f64,
) -> (f64, f64) {
    let n = c.depth.len();
    let m = c.loops.len();
    let mut rng = Rng(match parts {
        Parts::Random(s, _) => s.wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1,
        _ => 1,
    });
    // `u(sign)`: position within a spread, +1 = high side.
    let mut next = 0;
    let mut pick = |slow: f64| match parts {
        Parts::Corner(Corner::Slow) => slow,
        Parts::Corner(Corner::Fast) => -slow,
        Parts::Random(..) => rng.unit(),
        Parts::Set(v, _) => {
            next += 1;
            v[next - 1]
        }
    };
    let w = match parts {
        Parts::Random(_, w) | Parts::Set(_, w) => w,
        _ => BOOKWIDE,
    };
    let cores: Vec<Core> = (0..n)
        .map(|_| {
            let flux = match parts {
                Parts::Random(..) | Parts::Set(..) => MID[0] * (1.0 + BOOK[0] * w.flux * pick(0.0)).max(0.2),
                _ => MID[0],
            };
            let threshold = match parts {
                Parts::Corner(Corner::Slow) => MID[1] * (1.0 + BOOK[1]),
                Parts::Corner(Corner::Fast) => 0.15,
                Parts::Random(..) | Parts::Set(..) => (0.185 + 0.035 * w.threshold * pick(0.0)).max(0.02),
            };
            let gs = MID[2] * (1.0 + BOOK[2] * w.gs * pick(1.0)).max(0.2);
            let squareness = match parts {
                Parts::Random(..) | Parts::Set(..) => sq + 0.025 * (1.0 + pick(0.0)),
                _ => sq,
            };
            Core { flux, threshold, gs, squareness }
        })
        .collect();
    let mut net = Net::new(cores, c.loops.clone(), diode, 1.0, MID[5], 0.0);
    for j in 0..m {
        net.k[j] = (1.0 + BOOK[4] * w.diode * pick(1.0)).max(0.1);
        net.r[j] = MID[5] * (1.0 + BOOK[5] * w.r * pick(1.0)).max(0.1);
        if let (Parts::Random(..) | Parts::Set(..), Diode::Cuox(d)) = (parts, diode) {
            if w.disc_area + w.disc_knee + w.disc_cap > 0.0 {
                let mut vary = |a: f64| (1.0 + a * pick(0.0)).max(0.1);
                net.diode[j] = Diode::Cuox(Disc {
                    area: d.area * vary(w.disc_area),
                    vk: d.vk * vary(w.disc_knee),
                    cap: d.cap * vary(w.disc_cap),
                    ..d
                });
            }
        }
        net.l[j] = match parts {
            Parts::Random(..) | Parts::Set(..) => c.l[j] * (1.0 + 0.15 * w.l * pick(0.0)).max(0.05),
            _ => c.l[j],
        };
    }
    let amps: Vec<f64> = (0..n).map(|_| d.n0 * MID[3] * (1.0 + BOOK[3] * w.drive * pick(-1.0)).max(0.1)).collect();
    let rise = if matches!(parts, Parts::Corner(Corner::Fast)) { 1.0 } else { 2.0 };

    for &k in &c.set {
        net.phi[k] = net.cores[k].flux;
    }
    let (mut one, mut zero) = (1.0f64, 0.0f64);
    let mut drive = vec![0.0; n];
    let out = c.depth[c.outputs[0]];
    for phase in 0..2 * words.len() + out - 2 + out % 2 {
        if phase % 2 == 0 && phase / 2 < words.len() {
            for (j, &core) in c.inputs.iter().enumerate() {
                net.phi[core] = ((words[phase / 2] >> j) & 1) as f64 * net.cores[core].flux;
            }
        }
        for step in 0..(PHASE / DT) as usize {
            let t = (step as f64 + 0.5) * DT;
            let pulse = (t / rise).min(1.0).min((12.0 - t).max(0.0));
            for k in 0..n {
                drive[k] = if c.depth[k] % 2 == phase % 2 {
                    amps[k] * pulse
                } else if c.set.contains(&k) {
                    -amps[k] * pulse
                } else {
                    0.0
                };
            }
            net.step(&drive, DT);
        }
        if phase % 2 == (out - 1) % 2 && phase + 1 >= out {
            let b = (phase + 1 - out) / 2;
            if b < words.len() {
                for &o in &c.outputs {
                    let x = net.phi[o] / net.cores[o].flux;
                    if logic(words[b]) {
                        one = one.min(x);
                    } else {
                        zero = zero.max(x);
                    }
                }
                if one - zero < need {
                    break;
                }
            }
        }
    }
    (one, zero)
}

/// bit 0 = A, bit 1 = B
pub const WORDS: [u8; 24] = [1, 0, 0, 0, 0, 1, 1, 3, 1, 3, 3, 1, 2, 1, 2, 2, 3, 0, 1, 1, 1, 0, 2, 1];
pub const BITS: [u8; 20] = [1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1, 1, 1, 0, 1, 0, 0, 1];
pub fn a_not_b(w: u8) -> bool {
    w == 1
}
pub fn same(w: u8) -> bool {
    w == 1
}

fn corners(c: &Circuit, d: Design, diode: Diode, sq: f64, need: f64) -> f64 {
    let (o, z) = run(c, d, Parts::Corner(Corner::Slow), diode, sq, &WORDS, a_not_b, need);
    if o - z < need {
        return o - z;
    }
    let (o2, z2) = run(c, d, Parts::Corner(Corner::Fast), diode, sq, &WORDS, a_not_b, need);
    o.min(o2) - z.max(z2)
}

/// Fraction of `builds` randomly built circuits with margin of at least 0.5.
fn yields(c: &Circuit, d: Design, diode: Diode, sq: f64, words: &[u8], logic: fn(u8) -> bool, builds: u64) -> f64 {
    let good = (0..builds)
        .filter(|&s| {
            let (o, z) = run(c, d, Parts::Random(s + 1, BOOKWIDE), diode, sq, words, logic, 0.5);
            o - z >= 0.5
        })
        .count();
    good as f64 / builds as f64
}

fn diode(name: &str) -> Diode {
    let area = match name {
        "ge" => return Diode::Germanium,
        "cu0.2" => 0.2,
        _ => 0.4,
    };
    Diode::Cuox(Disc { area, ..NOMINAL })
}

/// Read passing chain designs ("diode S margin n0 n1 n2 l") from files.
fn designs(files: &[String]) -> Vec<(String, f64, f64, Design)> {
    let mut v = Vec::new();
    for f in files {
        for line in std::fs::read_to_string(f).expect("design file").lines() {
            let t: Vec<&str> = line.split_whitespace().collect();
            if t.len() == 7 && !line.starts_with('#') {
                let x: Vec<f64> = t[1..].iter().map(|s| s.parse().unwrap()).collect();
                v.push((t[0].to_string(), x[0], x[1], Design { n0: x[2], n1: x[3], n2: x[4], l: x[5] }));
            }
        }
    }
    v
}

fn parallel<T: Send>(n: usize, f: impl Fn(usize) -> T + Sync) -> Vec<T> {
    let mut v: Vec<(usize, T)> = std::thread::scope(|s| {
        let h: Vec<_> = (0..2)
            .map(|t| {
                let f = &f;
                s.spawn(move || (t..n).step_by(2).map(|i| (i, f(i))).collect::<Vec<_>>())
            })
            .collect();
        h.into_iter().flat_map(|h| h.join().unwrap()).collect()
    });
    v.sort_by_key(|p| p.0);
    v.into_iter().map(|p| p.1).collect()
}

/// For each diode and squareness: rank passing chain designs by yield of
/// random 10-core chains, then try the inhibit gate on the best of them.
pub fn report(files: &[String]) {
    let all = designs(files);
    for sq in [0.9, 0.8] {
        for name in ["ge", "cu0.2", "cu0.4"] {
            let dd = diode(name);
            let list: Vec<Design> = all.iter().filter(|x| x.0 == name && x.1 == sq).map(|x| x.3).collect();
            println!("\n== {name}, S={sq}: {} chain designs pass the corners ==", list.len());
            if list.is_empty() {
                continue;
            }
            let quick = parallel(list.len(), |i| yields(&chain(list[i], 10), list[i], dd, sq, &BITS, same, 10));
            let mut order: Vec<usize> = (0..list.len()).collect();
            order.sort_by(|&a, &b| quick[b].total_cmp(&quick[a]).then(list[a].n0.total_cmp(&list[b].n0)));
            order.truncate(6);
            let fine = parallel(order.len(), |i| {
                let d = list[order[i]];
                yields(&chain(d, 10), d, dd, sq, &BITS, same, 100)
            });
            for (i, &j) in order.iter().enumerate() {
                let d = list[j];
                println!("chain N0={} N1={} N2={} L={}: random builds working {:.0}%", d.n0, d.n1, d.n2, d.l, 100.0 * fine[i]);
            }
            // inhibit gate
            let mut cases = Vec::new();
            for &j in &order {
                let d = list[j];
                for extra in [0.0, 1.0, 2.0, 4.0] {
                    for scale in [1.0, 1.25, 1.5] {
                        cases.push((d, d.n2 + extra, (d.n1 * scale).round()));
                    }
                }
            }
            let m = parallel(cases.len(), |i| {
                let (d, ni, n1b) = cases[i];
                corners(&inhibit(d, ni, n1b), d, dd, sq, 0.3)
            });
            let pass: Vec<usize> = (0..cases.len()).filter(|&i| m[i] >= 0.5).collect();
            println!("inhibit: {} of {} variants pass both corners", pass.len(), cases.len());
            let y = parallel(pass.len(), |i| {
                let (d, ni, n1b) = cases[pass[i]];
                yields(&inhibit(d, ni, n1b), d, dd, sq, &WORDS, a_not_b, 20)
            });
            let mut best: Vec<usize> = (0..pass.len()).collect();
            best.sort_by(|&a, &b| y[b].total_cmp(&y[a]));
            for &i in best.iter().take(3) {
                let (d, ni, n1b) = cases[pass[i]];
                let fine = yields(&inhibit(d, ni, n1b), d, dd, sq, &WORDS, a_not_b, 100);
                println!(
                    "  N0={} N1={} N2={} L={} Ni={ni} N1b={n1b}: corner margin {:.3}, random builds {:.0}%",
                    d.n0, d.n1, d.n2, d.l, m[pass[i]], 100.0 * fine
                );
            }
        }
    }
}

/// The inhibit gate with its output loop threading two receivers, each followed
/// by its own tail. `n1g`: turns on the gate core's output winding.
pub fn inhibit2(d: Design, ni: f64, n1g: f64) -> Circuit {
    let mut c = inhibit(d, ni, d.n1);
    // cores 11..15 copy the tail 7..11
    c.depth.extend([4, 5, 6, 7]);
    c.loops[6] = vec![(6, n1g), (7, d.n2), (11, d.n2)];
    c.loops.extend((11..14).map(|k| vec![(k, d.n1), (k + 1, d.n2)]));
    c.l = vec![d.l; c.loops.len()];
    c.outputs = vec![10, 14];
    c
}

const BUILDS: usize = 100;

fn percent(c: &Circuit, d: Design, dd: Diode, sq: f64, w: Spread) -> usize {
    parallel(BUILDS, |s| {
        let (o, z) = run(c, d, Parts::Random(s as u64 + 1, w), dd, sq, &WORDS, a_not_b, 0.5);
        (o - z >= 0.5) as usize
    })
    .into_iter()
    .sum()
}

pub fn margins() {
    let base = Design { n0: 22.0, n1: 31.0, n2: 6.0, l: 40.0 };
    let cases = [("ge", base, 0.9), ("cu0.2", base, 0.9), ("cu0.2", Design { l: 60.0, ..base }, 0.8)];
    for (name, d, sq) in cases {
        let dd = diode(name);
        let c = inhibit(d, 8.0, d.n1);
        println!("\n== {name} S={sq} L={}: percent of {BUILDS} random inhibit gates working ==", d.l);
        type Set = fn(&mut Spread, f64);
        let params: [(&str, f64, Set); 7] = [
            ("flux", BOOK[0], |w, x| w.flux = x),
            ("threshold", 0.035 / 0.185, |w, x| w.threshold = x),
            ("switch const", BOOK[2], |w, x| w.gs = x),
            ("diode drop", BOOK[4], |w, x| w.diode = x),
            ("resistance", BOOK[5], |w, x| w.r = x),
            ("inductance", 0.15, |w, x| w.l = x),
            ("drive", BOOK[3], |w, x| w.drive = x),
        ];
        for (label, unit, set) in params {
            print!("{label:<13}");
            for m in [2.0, 3.0, 4.0, 6.0] {
                if unit * m > 0.9 {
                    break;
                }
                let mut w = BOOKWIDE;
                set(&mut w, m);
                print!("  +-{:.0}%: {}", 100.0 * unit * m, percent(&c, d, dd, sq, w));
            }
            println!();
        }
        print!("all together ");
        for m in [1.0, 1.5, 2.0, 2.5, 3.0] {
            let w = Spread { flux: m, threshold: m, gs: m, diode: m, r: m.min(2.0), l: m, drive: m, ..BOOKWIDE };
            print!("  x{m}: {}", percent(&c, d, dd, sq, w));
        }
        println!();
        print!("squareness at least");
        for low in [0.9, 0.85, 0.8, 0.75, 0.7] {
            // squareness is drawn from [low, low + 0.05]
            print!("  {low}: {}", percent(&c, d, dd, low, BOOKWIDE));
        }
        println!();
        if name != "ge" {
            type Disc3 = (&'static str, fn(&mut Spread, f64));
            let discs: [Disc3; 3] =
                [("disc area", |w, x| w.disc_area = x), ("disc knee", |w, x| w.disc_knee = x), ("disc capacit.", |w, x| w.disc_cap = x)];
            for (label, set) in discs {
                print!("{label:<13}");
                for x in [0.2, 0.4, 0.6, 0.8] {
                    let mut w = BOOKWIDE;
                    set(&mut w, x);
                    print!("  +-{:.0}%: {}", 100.0 * x, percent(&c, d, dd, sq, w));
                }
                println!();
            }
        }
    }
}

pub fn fanout() {
    let base = Design { n0: 22.0, n1: 31.0, n2: 6.0, l: 40.0 };
    for (name, sq) in [("ge", 0.9), ("cu0.2", 0.9), ("cu0.2", 0.8)] {
        let dd = diode(name);
        let mut cases = Vec::new();
        for n0 in [22.0, 29.0, 38.0, 48.0] {
            for l in [25.0, 40.0, 60.0, 100.0] {
                for n1g in [31.0, 40.0, 52.0, 66.0] {
                    cases.push((Design { n0, l, ..base }, n1g));
                }
            }
        }
        let m = parallel(cases.len(), |i| {
            let (d, n1g) = cases[i];
            corners(&inhibit2(d, 8.0, n1g), d, dd, sq, 0.3)
        });
        let mut pass: Vec<usize> = (0..cases.len()).filter(|&i| m[i] >= 0.5).collect();
        pass.sort_by(|&a, &b| m[b].total_cmp(&m[a]));
        println!("\n== fan-out 2, {name} S={sq}: {} of {} variants pass both corners ==", pass.len(), cases.len());
        for &i in pass.iter().take(5) {
            let (d, n1g) = cases[i];
            let y = percent(&inhibit2(d, 8.0, n1g), d, dd, sq, BOOKWIDE);
            println!("N0={} N1={} N2={} L={} gate output {n1g} turns: margin {:.3}, random builds {y}%", d.n0, d.n1, d.n2, d.l, m[i]);
        }
    }
}

/// A or B: both input windings on the gate core wound the same way.
pub fn or_gate(d: Design) -> Circuit {
    let mut c = inhibit(d, d.n2, d.n1);
    c.loops[5] = vec![(5, d.n1), (6, d.n2)];
    c
}

/// NOT B: an inhibit gate whose A chain starts at a constant-ONE core.
pub fn not_gate(d: Design, ni: f64) -> Circuit {
    let mut c = inhibit(d, ni, d.n1);
    c.set = vec![0];
    c.inputs = vec![3];
    c
}

type Gate = (&'static str, Circuit, Vec<u8>, fn(u8) -> bool);

fn gates(d: Design) -> [Gate; 3] {
    [
        ("inhibit", inhibit(d, 8.0, d.n1), WORDS.to_vec(), a_not_b),
        ("or", or_gate(d), WORDS.to_vec(), |w| w != 0),
        ("not", not_gate(d, 8.0), BITS.to_vec(), |w| w == 0),
    ]
}

fn spread(x: f64, cuox: bool) -> Spread {
    let disc = if cuox { 0.1 * x } else { 0.0 };
    Spread { flux: x, threshold: x, gs: x, diode: x, r: x.min(2.0), l: x, drive: x, disc_area: disc, disc_knee: disc, disc_cap: disc }
}

/// Smallest margin found by flipping one quantity of one part at a time,
/// starting from several extreme builds. Stops below 0.5.
fn worst(g: &Gate, d: Design, dd: Diode, sq: f64, w: Spread) -> f64 {
    let (_, c, words, logic) = g;
    let cuox = w.disc_area > 0.0;
    let vars = 5 * c.depth.len() + (3 + if cuox { 3 } else { 0 }) * c.loops.len();
    let eval = |v: &[f64]| {
        let (o, z) = run(c, d, Parts::Set(v, w), dd, sq, words, *logic, -9.0);
        o - z
    };
    let mut lowest = 9.0f64;
    let mut rng = Rng(0x1890);
    for start in 0..4 {
        let mut v: Vec<f64> = (0..vars)
            .map(|_| match start {
                0 => 1.0,
                1 => -1.0,
                _ => rng.unit().signum(),
            })
            .collect();
        let mut here = eval(&v);
        for _pass in 0..3 {
            let mut moved = false;
            // try two flips at a time (one per thread), keep the worse
            for pair in (0..vars).collect::<Vec<_>>().chunks(2) {
                let m = parallel(pair.len(), |j| {
                    let mut t = v.clone();
                    t[pair[j]] = -t[pair[j]];
                    eval(&t)
                });
                let j = if m.len() > 1 && m[1] < m[0] { 1 } else { 0 };
                if m[j] < here - 1e-4 {
                    v[pair[j]] = -v[pair[j]];
                    here = m[j];
                    moved = true;
                }
                if here < 0.5 {
                    return here;
                }
            }
            if !moved {
                break;
            }
        }
        lowest = lowest.min(here);
    }
    lowest
}

pub fn sorting() {
    let base = Design { n0: 22.0, n1: 31.0, n2: 6.0, l: 40.0 };
    for (name, sq) in [("ge", 0.9), ("cu0.2", 0.9)] {
        let dd = diode(name);
        println!("\n== {name} S={sq} N0=22 N1=31 N2=6 L=40 ==");
        for g in gates(base) {
            // random builds at book spreads first
            let ok = percent_of(&g, base, dd, sq);
            print!("{:<8} random builds {ok}%; worst case at x", g.0);
            let mut limit = 0.0;
            for x in [0.25, 0.5, 0.75, 1.0, 1.25, 1.5] {
                let m = worst(&g, base, dd, sq, spread(x, name != "ge"));
                print!("  {x}: {m:.2}");
                if m < 0.5 {
                    break;
                }
                limit = x;
            }
            println!("  -> holds to x{limit}");
        }
    }
}

fn percent_of(g: &Gate, d: Design, dd: Diode, sq: f64) -> usize {
    let (_, c, words, logic) = g;
    parallel(BUILDS, |s| {
        let (o, z) = run(c, d, Parts::Random(s as u64 + 1, BOOKWIDE), dd, sq, words, *logic, 0.5);
        (o - z >= 0.5) as usize
    })
    .into_iter()
    .sum()
}
