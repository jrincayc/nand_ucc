//! Clocked circuits on the network solver: chains and an inhibit gate
//! (output = A and not B), with worst-case corners or randomly varied parts.
use super::chain::{Corner, Design};
use super::cuox::{Diode, Disc, NOMINAL};
use super::net::{Core, Net};
use super::{BOOK, mid};

const DT: f64 = 0.05;
static PHASE_BITS: std::sync::atomic::AtomicU64 = std::sync::atomic::AtomicU64::new(0x402C000000000000); // 14.0
static GS_SCALE: std::sync::atomic::AtomicU64 = std::sync::atomic::AtomicU64::new(0x3FF0000000000000); // 1.0
fn demo_kd() -> f64 { static K: std::sync::OnceLock<f64> = std::sync::OnceLock::new(); *K.get_or_init(|| std::env::var("DEMO_KD").ok().and_then(|v| v.parse().ok()).unwrap_or(1.0)) }
fn gs_scale() -> f64 { f64::from_bits(GS_SCALE.load(std::sync::atomic::Ordering::Relaxed)) }
fn phase_us() -> f64 { f64::from_bits(PHASE_BITS.load(std::sync::atomic::Ordering::Relaxed)) }
static DRIVE_LS: std::sync::atomic::AtomicU64 = std::sync::atomic::AtomicU64::new(0);
static DRIVE_M: std::sync::atomic::AtomicU64 = std::sync::atomic::AtomicU64::new(0x3FF0000000000000); // 1.0
static SINE: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);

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
    pub bit_of: Vec<usize>,             // which word bit drives inputs[j] (empty: j)
    pub expect: Option<fn(u8, usize) -> bool>, // expected value per output, if they differ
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
        bit_of: vec![],
        expect: None,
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
        bit_of: vec![],
        expect: None,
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
                Parts::Random(..) | Parts::Set(..) => mid(0) * (1.0 + BOOK[0] * w.flux * pick(0.0)).max(0.2),
                _ => mid(0),
            };
            let threshold = match parts {
                Parts::Corner(Corner::Slow) => mid(1) * (1.0 + BOOK[1]),
                Parts::Corner(Corner::Fast) => 0.15 * mid(1) / 0.21,
                Parts::Random(..) | Parts::Set(..) => ((0.185 + 0.035 * w.threshold * pick(0.0)).max(0.02)) * mid(1) / 0.21,
            };
            let gs = gs_scale() * mid(2) * (1.0 + BOOK[2] * w.gs * pick(1.0)).max(0.2);
            let squareness = match parts {
                Parts::Random(..) | Parts::Set(..) => sq + 0.025 * (1.0 + pick(0.0)),
                _ => sq,
            };
            Core { flux, threshold, gs, squareness }
        })
        .collect();
    let mut net = Net::new(cores, c.loops.clone(), diode, 1.0, mid(5), 0.0);
    for j in 0..m {
        net.k[j] = (1.0 + BOOK[4] * w.diode * pick(1.0)).max(0.1) * demo_kd();
        net.r[j] = mid(5) * (1.0 + BOOK[5] * w.r * pick(1.0)).max(0.1);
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
    let amps: Vec<f64> = (0..n).map(|_| d.n0 * mid(3) * (1.0 + BOOK[3] * w.drive * pick(-1.0)).max(0.1)).collect();
    let rise = if matches!(parts, Parts::Corner(Corner::Fast)) { 1.0 } else { 2.0 };

    for &k in &c.set {
        net.phi[k] = net.cores[k].flux;
    }
    let (mut one, mut zero) = (1.0f64, 0.0f64);
    let mut drive = vec![0.0; n];
    let out = c.depth[c.outputs[0]];
    for phase in 0..2 * words.len() + out - 2 + out % 2 {
        if phase / 2 < words.len() && (words[phase / 2] >> (3 + phase % 2)) & 1 == 1 {
            // clock stopped at this phase boundary: no drive at all for 20 phase lengths
            let zero_drive = vec![0.0; n];
            for _ in 0..20 * (phase_us() / DT) as usize {
                net.step(&zero_drive, DT);
            }
        }
        if phase / 2 < words.len() {
            for (j, &core) in c.inputs.iter().enumerate() {
                if c.depth[core] % 2 != phase % 2 {
                    continue;
                }
                let bj = c.bit_of.get(j).copied().unwrap_or(j);
                net.phi[core] = ((words[phase / 2] >> bj) & 1) as f64 * net.cores[core].flux;
            }
        }
        let phase_len = phase_us();
        let ls = f64::from_bits(DRIVE_LS.load(std::sync::atomic::Ordering::Relaxed));
        let mult = f64::from_bits(DRIVE_M.load(std::sync::atomic::Ordering::Relaxed));
        let i0 = mid(3) * d.n0 / 29.0;
        let (mut cur, mut eback) = (0.0f64, 0.0f64);
        for step in 0..(phase_len / DT) as usize {
            let t = (step as f64 + 0.5) * DT;
            let pulse = if ls > 0.0 {
                // string driven from a half-sine voltage source behind inductance ls (uH), current cannot go negative (rectifier)
                let w = std::f64::consts::PI / phase_len;
                let vs = w * ls * i0 * (w * t).cos();
                cur = (cur + DT / ls * (vs - eback)).max(0.0);
                (cur / i0).min(4.0)
            } else if SINE.load(std::sync::atomic::Ordering::Relaxed) { (std::f64::consts::PI * t / phase_len).sin().max(0.0) } else { (t / rise).min(1.0).min((phase_len - 2.0 - t).max(0.0)) };
            for k in 0..n {
                drive[k] = if c.depth[k] % 2 == phase % 2 {
                    amps[k] * pulse
                } else if c.set.contains(&k) {
                    -amps[k] * pulse
                } else {
                    0.0
                };
            }
            let before: Vec<f64> = if ls > 0.0 { net.phi.clone() } else { vec![] };
            net.step(&drive, DT);
            if ls > 0.0 {
                // reflected emf of the driven cores (29 turns each), times the number of identical cores in series
                let mut e = 0.0;
                for k in 0..n {
                    if c.depth[k] % 2 == phase % 2 {
                        e += -29.0 * (net.phi[k] - before[k]) / DT;
                    }
                }
                eback = (e * mult).max(0.0);
            }
        }
        if phase % 2 == (out - 1) % 2 && phase + 1 >= out {
            let b = (phase + 1 - out) / 2;
            if b < words.len() {
                for (idx, &o) in c.outputs.iter().enumerate() {
                    let x = net.phi[o] / net.cores[o].flux;
                    let want = match c.expect {
                        Some(f) => f(words[b], idx),
                        None => logic(words[b]),
                    };
                    if want {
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
    worst_n(g, d, dd, sq, w, 4)
}

fn worst_n(g: &Gate, d: Design, dd: Diode, sq: f64, w: Spread, starts: usize) -> f64 {
    let (_, c, words, logic) = g;
    let cuox = w.disc_area > 0.0;
    let vars = 5 * c.depth.len() + (3 + if cuox { 3 } else { 0 }) * c.loops.len();
    let eval = |v: &[f64]| {
        let (o, z) = run(c, d, Parts::Set(v, w), dd, sq, words, *logic, -9.0);
        o - z
    };
    let mut lowest = 9.0f64;
    let mut rng = Rng(0x1890);
    for start in 0..starts {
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

/// Widen one quantity at a time from the x0.5 copper oxide sorting limits.
pub fn loosen() {
    let base = Design { n0: 22.0, n1: 31.0, n2: 6.0, l: 40.0 };
    let dd = diode("cu0.2");
    let g = &gates(base)[0];
    let b = spread(0.5, true);
    println!("inhibit gate, cuox 0.2 cm2, S=0.9; all at x0.5 except one, widened by a factor m");
    println!("(margin must stay >= 0.5; 2 search starts, so a little optimistic)");
    type Set = fn(&mut Spread, f64);
    let list: [(&str, f64, Set); 10] = [
        ("flux", b.flux, |w, v| w.flux = v),
        ("threshold", b.threshold, |w, v| w.threshold = v),
        ("switch const", b.gs, |w, v| w.gs = v),
        ("diode drop", b.diode, |w, v| w.diode = v),
        ("resistance", b.r, |w, v| w.r = v),
        ("inductance", b.l, |w, v| w.l = v),
        ("drive", b.drive, |w, v| w.drive = v),
        ("disc area", b.disc_area, |w, v| w.disc_area = v),
        ("disc knee", b.disc_knee, |w, v| w.disc_knee = v),
        ("disc capacit.", b.disc_cap, |w, v| w.disc_cap = v),
    ];
    for (name, unit, set) in list {
        let mut best = 1.0;
        let mut res = Vec::new();
        for m in [2.0, 4.0, 8.0] {
            if name == "resistance" && unit * m > 2.0 { break; }
            let mut w = b;
            set(&mut w, unit * m);
            let x = worst_n(g, base, dd, 0.9, w, 2);
            res.push(format!("x{m}: {x:.2}"));
            if x < 0.5 { break; }
            best = m;
        }
        println!("{name:<13} ok to x{best} (+-{:.1}%)   [{}]", 100.0 * unit * best * if name.starts_with("disc") { 1.0 } else { 1.0 }, res.join(", "));
    }
}

/// All the loosened limits at once.
pub fn combined() {
    let base = Design { n0: 22.0, n1: 31.0, n2: 6.0, l: 40.0 };
    let dd = diode("cu0.2");
    let loose = Spread { flux: 2.0, threshold: 2.0, gs: 4.0, diode: 0.5, r: 2.0, l: 2.0, drive: 2.0, disc_area: 0.05, disc_knee: 0.1, disc_cap: 0.4 };
    println!("combined loose limits: flux +-16%, threshold +-38%, switch const +-30%, drop +-7.5%, R +-86%, L +-30%, drive +-22%, disc area +-5%, knee +-10%, capacitance +-40%");
    for g in gates(base) {
        let m = worst_n(&g, base, dd, 0.9, loose, 2);
        println!("{:<8} worst margin found {m:.2}", g.0);
    }
}

/// Interpolate (geometrically) from the x0.5 limits (t=0) to the loose set (t=1).
pub fn between() {
    let base = Design { n0: 22.0, n1: 31.0, n2: 6.0, l: 40.0 };
    let dd = diode("cu0.2");
    let b = spread(0.5, true);
    let loose = Spread { flux: 2.0, threshold: 2.0, gs: 4.0, diode: 0.5, r: 2.0, l: 2.0, drive: 2.0, disc_area: 0.05, disc_knee: 0.1, disc_cap: 0.4 };
    let g = &gates(base)[0];
    for t in [0.25, 0.5, 0.75] {
        let f = |a: f64, z: f64| a * (z / a).powf(t);
        let w = Spread { flux: f(b.flux, loose.flux), threshold: f(b.threshold, loose.threshold), gs: f(b.gs, loose.gs), diode: f(b.diode, loose.diode),
            r: f(b.r, loose.r), l: f(b.l, loose.l), drive: f(b.drive, loose.drive), disc_area: f(b.disc_area, loose.disc_area),
            disc_knee: f(b.disc_knee, loose.disc_knee), disc_cap: f(b.disc_cap, loose.disc_cap) };
        let m = worst_n(g, base, dd, 0.9, w, 2);
        println!("t={t}: flux +-{:.1}% drop +-{:.1}% area +-{:.1}% drive +-{:.1}% knee +-{:.1}% -> margin {m:.2}",
            780.0 * w.flux / 100.0, 1500.0 * w.diode / 100.0, 100.0 * w.disc_area, 1110.0 * w.drive / 100.0, 100.0 * w.disc_knee);
    }
}

// ---------------------------------------------------------------- full adder

#[derive(Clone, Copy, PartialEq)]
enum Kind {
    Input,
    Pass,
    Or,
    Inhibit,
}

pub struct Netlist {
    pub depth: Vec<usize>,
    pub name: Vec<String>,
    pub kind: Vec<Kind>,
    /// consumers of each core: (receiver, wound against the signal)
    pub cons: Vec<Vec<(usize, bool)>>,
    pub src: Vec<Vec<usize>>,
    pub bit: Vec<usize>,
    delayed: Vec<(usize, usize, usize)>,
}

impl Netlist {
    fn new() -> Self {
        Netlist { depth: vec![], name: vec![], kind: vec![], cons: vec![], src: vec![], bit: vec![], delayed: vec![] }
    }
    fn add(&mut self, name: &str, depth: usize, kind: Kind) -> usize {
        self.depth.push(depth);
        self.name.push(name.to_string());
        self.kind.push(kind);
        self.cons.push(vec![]);
        self.src.push(vec![]);
        self.bit.push(usize::MAX);
        self.depth.len() - 1
    }
    /// The signal of `s` brought to depth `d` through pass cores.
    fn at(&mut self, s: usize, d: usize) -> usize {
        if self.depth[s] == d {
            return s;
        }
        if let Some(&(_, _, c)) = self.delayed.iter().find(|x| x.0 == s && x.1 == d) {
            return c;
        }
        let prev = self.at(s, d - 1);
        let c = self.add(&format!("{}'", self.name[s]), d, Kind::Pass);
        self.cons[prev].push((c, false));
        self.src[c].push(prev);
        self.delayed.push((s, d, c));
        c
    }
    fn gate(&mut self, name: &str, kind: Kind, x: usize, y: usize) -> usize {
        let d = self.depth[x].max(self.depth[y]) + 1;
        let (xs, ys) = (self.at(x, d - 1), self.at(y, d - 1));
        let g = self.add(name, d, kind);
        self.cons[xs].push((g, false));
        self.cons[ys].push((g, kind == Kind::Inhibit));
        self.src[g] = vec![xs, ys];
        g
    }
}

#[derive(Clone)]
enum E {
    I(usize),
    H(Box<E>, Box<E>),
    O(Box<E>, Box<E>),
}
fn ei(b: usize) -> E { E::I(b) }
fn eh(x: E, y: E) -> E { E::H(Box::new(x), Box::new(y)) }
fn eo(x: E, y: E) -> E { E::O(Box::new(x), Box::new(y)) }
fn eand(p: E, q: E) -> E { eh(p.clone(), eh(p, q)) }
fn exor(p: E, q: E) -> E { eo(eh(p.clone(), q.clone()), eh(q, p)) }

fn build(n: &mut Netlist, e: &E) -> usize {
    match e {
        E::I(b) => {
            let c = n.add(["A", "B", "C"][*b], 0, Kind::Input);
            n.bit[c] = *b;
            c
        }
        E::H(x, y) => {
            let (p, q) = (build(n, x), build(n, y));
            n.gate("inh", Kind::Inhibit, p, q)
        }
        E::O(x, y) => {
            let (p, q) = (build(n, x), build(n, y));
            n.gate("or", Kind::Or, p, q)
        }
    }
}

/// share = true: one core per signal, a signal with several users fans out.
/// share = false: every use rebuilds its own copy, so every loop has one receiver.
pub fn full_adder_net(share: bool) -> (Netlist, usize, usize) {
    let mut n = Netlist::new();
    let (sum, cout);
    if share {
        let mk = |n: &mut Netlist, nm: &str, b: usize| { let c = n.add(nm, 0, Kind::Input); n.bit[c] = b; c };
        let (a, b, c) = (mk(&mut n, "A", 0), mk(&mut n, "B", 1), mk(&mut n, "Cin", 2));
        let ab = n.gate("A>B", Kind::Inhibit, a, b);
        let ba = n.gate("B>A", Kind::Inhibit, b, a);
        let x = n.gate("A^B", Kind::Or, ab, ba);
        let cx = n.gate("C>x", Kind::Inhibit, c, x);
        let xc = n.gate("x>C", Kind::Inhibit, x, c);
        sum = n.gate("Sum", Kind::Or, cx, xc);
        let a_b = n.gate("AB", Kind::Inhibit, a, ab);
        let c_x = n.gate("Cx", Kind::Inhibit, c, cx);
        cout = n.gate("Cout", Kind::Or, a_b, c_x);
    } else {
        let x = || exor(ei(0), ei(1));
        sum = build(&mut n, &exor(ei(2), x()));
        cout = build(&mut n, &eo(eand(ei(0), ei(1)), eand(ei(2), x())));
    }
    let d = n.depth[sum].max(n.depth[cout]);
    let (sum, cout) = (n.at(sum, d), n.at(cout, d));
    (n, sum, cout)
}

/// Turns on a loop whose source feeds `k` receivers: n1 times `scale(k)`.
fn loop_turns(n1: f64, k: usize, extra: f64) -> f64 {
    (n1 * (1.0 + extra * (k as f64 - 1.0))).round()
}

pub fn adder(d: Design, ni: f64, extra: f64, share: bool) -> Circuit {
    let (n, sum, cout) = full_adder_net(share);
    adder_from(n, sum, cout, d, ni, extra)
}

/// Shared adder, but each shared gate output first goes into a one-receiver buffer core that does the fan-out.
pub fn full_adder_buf() -> (Netlist, usize, usize) {
    // Every loop has at most two receivers: A and Cin are written into two input cores each,
    // and each shared gate output goes through a one-receiver buffer core.
    let mut n = Netlist::new();
    let mk = |n: &mut Netlist, nm: &str, b: usize| { let c = n.add(nm, 0, Kind::Input); n.bit[c] = b; c };
    let (a1, a2, b) = (mk(&mut n, "A", 0), mk(&mut n, "A2", 0), mk(&mut n, "B", 1));
    let (c1, c2) = (mk(&mut n, "Cin", 2), mk(&mut n, "Cin2", 2));
    let ab0 = n.gate("A>B", Kind::Inhibit, a1, b);
    let ab = n.at(ab0, n.depth[ab0] + 1);
    let ba = n.gate("B>A", Kind::Inhibit, b, a1);
    let x0 = n.gate("A^B", Kind::Or, ab, ba);
    let x = n.at(x0, n.depth[x0] + 1);
    let cx0 = n.gate("C>x", Kind::Inhibit, c1, x);
    let cx = n.at(cx0, n.depth[cx0] + 1);
    let xc = n.gate("x>C", Kind::Inhibit, x, c1);
    let mut sum = n.gate("Sum", Kind::Or, cx, xc);
    let a_b = n.gate("AB", Kind::Inhibit, a2, ab);
    let c_x = n.gate("Cx", Kind::Inhibit, c2, cx);
    let mut cout = n.gate("Cout", Kind::Or, a_b, c_x);
    let d = n.depth[sum].max(n.depth[cout]);
    sum = n.at(sum, d);
    cout = n.at(cout, d);
    (n, sum, cout)
}

pub fn adder_from(n: Netlist, sum: usize, cout: usize, d: Design, ni: f64, extra: f64) -> Circuit {
    let mut loops = vec![];
    for s in 0..n.depth.len() {
        if n.cons[s].is_empty() {
            continue;
        }
        let mut w = vec![(s, loop_turns(d.n1, n.cons[s].len(), extra))];
        for &(t, rev) in &n.cons[s] {
            w.push((t, if rev { -ni } else { d.n2 }));
        }
        loops.push(w);
    }
    Circuit {
        depth: n.depth.clone(),
        l: vec![d.l; loops.len()],
        loops,
        set: vec![],
        inputs: (0..n.depth.len()).filter(|&i| n.kind[i] == Kind::Input).collect(),
        bit_of: (0..n.depth.len()).filter(|&i| n.kind[i] == Kind::Input).map(|i| n.bit[i]).collect(),
        outputs: vec![sum, cout],
        expect: Some(|w, idx| {
            let ones = (w & 1) + ((w >> 1) & 1) + ((w >> 2) & 1);
            if idx == 0 { ones % 2 == 1 } else { ones >= 2 }
        }),
    }
}

const ADDER_WORDS: [u8; 24] = [0, 5, 3, 7, 1, 6, 2, 4, 7, 0, 6, 1, 5, 2, 3, 4, 7, 3, 0, 5, 2, 6, 1, 4];

fn adder_corners(c: &Circuit, d: Design, dd: Diode, sq: f64, need: f64) -> f64 {
    let f = |p| run(c, d, p, dd, sq, &ADDER_WORDS, |_| false, need);
    let (o, z) = f(Parts::Corner(Corner::Slow));
    if o - z < need {
        return o - z;
    }
    let (o2, z2) = f(Parts::Corner(Corner::Fast));
    o.min(o2) - z.max(z2)
}

fn adder_yield(c: &Circuit, d: Design, dd: Diode, sq: f64, w: Spread, builds: usize) -> usize {
    parallel(builds, |s| {
        let (o, z) = run(c, d, Parts::Random(s as u64 + 1, w), dd, sq, &ADDER_WORDS, |_| false, 0.5);
        (o - z >= 0.5) as usize
    })
    .into_iter()
    .sum()
}

pub fn adder_report() {
    let (n, _, _) = full_adder_net(true);
    let loops = n.cons.iter().filter(|c| !c.is_empty()).count();
    let fan: Vec<usize> = n.cons.iter().map(|c| c.len()).filter(|&k| k > 0).collect();
    println!("full adder: {} cores, {} loops, fan-outs {:?}, depth {}", n.depth.len(), loops, fan, n.depth.iter().max().unwrap());
    std::fs::write("adder.svg", adder_svg(&n)).unwrap();
    for (name, sq) in [("ge", 0.9), ("cu0.2", 0.9)] {
        let dd = diode(name);
        println!("\n== {name} S={sq} ==");
        let mut cases = vec![];
        for n0 in [29.0, 38.0] {
            for l in [60.0, 100.0] {
                for extra in [0.0, 0.5, 1.0] {
                    cases.push((Design { n0, n1: 31.0, n2: 6.0, l }, extra));
                }
            }
        }
        let m = parallel(cases.len(), |i| {
            let (d, e) = cases[i];
            adder_corners(&adder(d, 8.0, e, true), d, dd, sq, 0.3)
        });
        let mut idx: Vec<usize> = (0..cases.len()).collect();
        idx.sort_by(|&a, &b| m[b].total_cmp(&m[a]));
        for &i in idx.iter().take(4) {
            let (d, e) = cases[i];
            println!("N0={} L={} extra turns per extra receiver {e}: corner margin {:.3}", d.n0, d.l, m[i]);
        }
        let (d, e) = cases[idx[0]];
        if m[idx[0]] >= 0.5 {
            let y = adder_yield(&adder(d, 8.0, e, true), d, dd, sq, BOOKWIDE, 30);
            println!("best design: {y} of 30 random builds at book spreads work");
            let w = Spread { flux: 1.5, threshold: 1.5, gs: 1.5, diode: 1.5, r: 1.5, l: 1.5, drive: 1.5, ..BOOKWIDE };
            println!("                {} of 30 at 1.5 times the book spreads", adder_yield(&adder(d, 8.0, e, true), d, dd, sq, w, 30));
        }
    }
}

/// Boxes by clock depth, loops as lines to each receiver (dashed red: wound against).
fn adder_svg(n: &Netlist) -> String {
    let maxd = *n.depth.iter().max().unwrap();
    let mut rows = vec![0usize; maxd + 1];
    let mut pos = vec![(0.0f64, 0.0f64); n.depth.len()];
    for i in 0..n.depth.len() {
        let r = rows[n.depth[i]];
        rows[n.depth[i]] += 1;
        pos[i] = (70.0 + 120.0 * n.depth[i] as f64, 50.0 + 46.0 * r as f64);
    }
    let h = 50.0 + 46.0 * *rows.iter().max().unwrap() as f64 + 20.0;
    let w = 70.0 + 120.0 * maxd as f64 + 90.0;
    let mut s = format!("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' font-family='sans-serif' font-size='11'>\n<rect width='100%' height='100%' fill='white'/>\n");
    s += "<text x='10' y='18' font-size='14'>Full adder from magnetic pulse-amplifier cores (inhibit and OR)</text>\n";
    s += "<text x='10' y='33' fill='#555'>Boxes: cores, by clock depth. Lines: diode loops. Red dashed: winding wound against the signal (inhibit). Grey boxes: delay cores.</text>\n";
    for t in 0..=maxd {
        s += &format!("<text x='{}' y='{}' fill='#888' text-anchor='middle'>{}</text>\n", 70.0 + 120.0 * t as f64, h - 4.0, if t == 0 { "inputs".to_string() } else { format!("read {t}") });
    }
    for i in 0..n.depth.len() {
        for &(t, rev) in &n.cons[i] {
            let (x1, y1, x2, y2) = (pos[i].0 + 30.0, pos[i].1, pos[t].0 - 30.0, pos[t].1);
            let (col, dash) = if rev { ("#c0392b", " stroke-dasharray='4 3'") } else { ("#2c5aa0", "") };
            s += &format!("<path d='M{x1},{y1} C{},{y1} {},{y2} {x2},{y2}' fill='none' stroke='{col}' stroke-width='1.4'{dash}/>\n", x1 + 40.0, x2 - 40.0);
        }
    }
    for i in 0..n.depth.len() {
        let fill = match n.kind[i] {
            Kind::Input => "#d5e8d4",
            Kind::Pass => "#eeeeee",
            Kind::Or => "#fff2cc",
            Kind::Inhibit => "#dae8fc",
        };
        let label = match n.kind[i] { Kind::Or => format!("{} (or)", n.name[i]), Kind::Inhibit => format!("{} (inh)", n.name[i]), _ => n.name[i].clone() };
        s += &format!("<rect x='{}' y='{}' width='60' height='24' rx='4' fill='{fill}' stroke='#333'/><text x='{}' y='{}' text-anchor='middle'>{label}</text>\n", pos[i].0 - 30.0, pos[i].1 - 12.0, pos[i].0, pos[i].1 + 4.0);
    }
    s + "</svg>\n"
}

pub fn adder_search() {
    for (name, sq) in [("ge", 0.9), ("cu0.2", 0.9)] {
        let dd = diode(name);
        let mut cases = vec![];
        for n0 in [29.0, 38.0, 48.0] {
            for l in [60.0, 100.0, 150.0] {
                for n1 in [31.0, 40.0, 52.0] {
                    for n2 in [6.0, 8.0] {
                        for extra in [0.0, 0.5] {
                            for ni in [8.0, 10.0, 12.0] {
                                cases.push((Design { n0, n1, n2, l }, extra, ni));
                            }
                        }
                    }
                }
            }
        }
        let m = parallel(cases.len(), |i| {
            let (d, e, ni) = cases[i];
            adder_corners(&adder(d, ni, e, true), d, dd, sq, 0.3)
        });
        let mut idx: Vec<usize> = (0..cases.len()).collect();
        idx.sort_by(|&a, &b| m[b].total_cmp(&m[a]));
        println!("\n== {name} S={sq}: {} of {} pass at 0.5 ==", m.iter().filter(|&&x| x >= 0.5).count(), cases.len());
        for &i in idx.iter().take(5) {
            let (d, e, ni) = cases[i];
            println!("N0={} N1={} N2={} L={} extra {e} Ni={ni}: margin {:.3}", d.n0, d.n1, d.n2, d.l, m[i]);
        }
        if m[idx[0]] >= 0.5 {
            let (d, e, ni) = cases[idx[0]];
            let c = adder(d, ni, e, true);
            println!("best: {} of 30 random builds at book spreads", adder_yield(&c, d, dd, sq, BOOKWIDE, 30));
            let w = Spread { flux: 1.5, threshold: 1.5, gs: 1.5, diode: 1.5, r: 1.5, l: 1.5, drive: 1.5, ..BOOKWIDE };
            println!("      {} of 30 at 1.5x the book spreads", adder_yield(&c, d, dd, sq, w, 30));
        }
    }
}

static PROBE: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(0);

static BUFMODE: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);

fn node_value(w: u8, _idx: usize) -> bool {
    let (n, _, _) = if BUFMODE.load(std::sync::atomic::Ordering::Relaxed) { full_adder_buf() } else { full_adder_net(true) };
    let mut v = vec![false; n.depth.len()];
    for i in 0..n.depth.len() {
        v[i] = match n.kind[i] {
            Kind::Input => (w >> n.bit[i]) & 1 == 1,
            Kind::Pass => v[n.src[i][0]],
            Kind::Or => v[n.src[i][0]] || v[n.src[i][1]],
            Kind::Inhibit => v[n.src[i][0]] && !v[n.src[i][1]],
        };
    }
    v[PROBE.load(std::sync::atomic::Ordering::Relaxed)]
}

pub fn adder_debug() {
    let d = Design { n0: 38.0, n1: 31.0, n2: 6.0, l: 60.0 };
    let dd = diode("ge");
    let (n, _, _) = full_adder_net(true);
    let base = adder(d, 10.0, 0.5, true);
    for i in 3..n.depth.len() {
        PROBE.store(i, std::sync::atomic::Ordering::Relaxed);
        let mut c = Circuit { depth: base.depth.clone(), loops: base.loops.clone(), l: base.l.clone(), set: vec![], inputs: base.inputs.clone(), bit_of: base.bit_of.clone(), outputs: vec![i], expect: Some(node_value) };
        c.l = base.l.clone();
        let f = |p| run(&c, d, p, dd, 0.9, &ADDER_WORDS, |_| false, -9.0);
        let (o, z) = f(Parts::Corner(Corner::Slow));
        let (o2, z2) = f(Parts::Corner(Corner::Fast));
        println!("{:>6} depth {} fanout {}: slow ONE {:.2} ZERO {:.2} | fast ONE {:.2} ZERO {:.2}", n.name[i], n.depth[i], n.cons[i].len(), o, z, o2, z2);
    }
}

fn adder_obj(c: &Circuit, d: Design, dd: Diode, sq: f64) -> f64 {
    let f = |p| run(c, d, p, dd, sq, &ADDER_WORDS, |_| false, -9.0);
    let (o, z) = f(Parts::Corner(Corner::Slow));
    let (o2, z2) = f(Parts::Corner(Corner::Fast));
    o.min(o2) - z.max(z2)
}

fn with_turns(base: &Circuit, t: &[f64]) -> Circuit {
    let mut k = 0;
    let loops = base
        .loops
        .iter()
        .map(|lp| {
            lp.iter()
                .map(|&(c, n)| {
                    let v = (c, n.signum() * t[k]);
                    k += 1;
                    v
                })
                .collect()
        })
        .collect();
    Circuit { depth: base.depth.clone(), l: base.l.clone(), loops, set: vec![], inputs: base.inputs.clone(), bit_of: base.bit_of.clone(), outputs: base.outputs.clone(), expect: base.expect }
}

/// Coordinate descent on every winding of the adder, worst of slow and fast corner.
pub fn adder_tune() {
    for (name, sq, d) in [
        ("ge", 0.9, Design { n0: 38.0, n1: 31.0, n2: 6.0, l: 60.0 }),
        ("cu0.2", 0.9, Design { n0: 29.0, n1: 40.0, n2: 6.0, l: 100.0 }),
    ] {
        let dd = diode(name);
        let base = adder(d, 10.0, 0.5, true);
        let mut t: Vec<f64> = base.loops.iter().flat_map(|lp| lp.iter().map(|&(_, n)| n.abs())).collect();
        let mut best = adder_obj(&with_turns(&base, &t), d, dd, sq);
        println!("\n== {name} S={sq} start margin {best:.3} ==");
        for sweep in 0..6 {
            let mut improved = false;
            for k in 0..t.len() {
                let steps = [1.0, -1.0, 3.0, -3.0];
                let m = parallel(4, |j| {
                    let mut u = t.clone();
                    u[k] = (u[k] + steps[j]).max(1.0);
                    adder_obj(&with_turns(&base, &u), d, dd, sq)
                });
                let (j, &mv) = m.iter().enumerate().max_by(|a, b| a.1.total_cmp(b.1)).unwrap();
                if mv > best + 1e-6 {
                    t[k] = (t[k] + steps[j]).max(1.0);
                    best = mv;
                    improved = true;
                }
            }
            println!("sweep {sweep}: margin {best:.3}");
            if best >= 0.9 || !improved {
                break;
            }
        }
        let c = with_turns(&base, &t);
        for (i, lp) in c.loops.iter().enumerate() {
            println!("loop {i}: {:?}", lp);
        }
        if best >= 0.5 {
            println!("{} of 30 random builds at book spreads", adder_yield(&c, d, dd, sq, BOOKWIDE, 30));
            let w = Spread { flux: 1.5, threshold: 1.5, gs: 1.5, diode: 1.5, r: 1.5, l: 1.5, drive: 1.5, ..BOOKWIDE };
            println!("{} of 30 at 1.5x book spreads", adder_yield(&c, d, dd, sq, w, 30));
        }
    }
}

pub fn adder_free() {
    let (n, _, _) = full_adder_net(false);
    let ins = n.kind.iter().filter(|&&k| k == Kind::Input).count();
    let pass = n.kind.iter().filter(|&&k| k == Kind::Pass).count();
    println!("fan-out-free adder: {} cores ({} inputs, {} pass/delay, {} gates), depth {}", n.depth.len(), ins, pass, n.depth.len() - ins - pass, n.depth.iter().max().unwrap());
    std::fs::write("adder_free.svg", adder_svg(&n)).unwrap();
    for (name, sq) in [("ge", 0.9), ("cu0.2", 0.9)] {
        let dd = diode(name);
        let mut cases = vec![];
        for n0 in [22.0, 29.0] {
            for l in [40.0, 60.0, 100.0] {
                for ni in [8.0, 10.0] {
                    cases.push((Design { n0, n1: 31.0, n2: 6.0, l }, ni));
                }
            }
        }
        let m = parallel(cases.len(), |i| {
            let (d, ni) = cases[i];
            adder_obj(&adder(d, ni, 0.0, false), d, dd, sq)
        });
        let mut idx: Vec<usize> = (0..cases.len()).collect();
        idx.sort_by(|&a, &b| m[b].total_cmp(&m[a]));
        println!("\n== {name} S={sq}: {} of {} pass at 0.5 ==", m.iter().filter(|&&x| x >= 0.5).count(), cases.len());
        for &i in idx.iter().take(4) {
            let (d, ni) = cases[i];
            println!("N0={} N1=31 N2=6 L={} Ni={ni}: corner margin {:.3}", d.n0, d.l, m[i]);
        }
        let (d, ni) = cases[idx[0]];
        if m[idx[0]] >= 0.5 {
            let c = adder(d, ni, 0.0, false);
            println!("best: {} of 30 random builds at book spreads", adder_yield(&c, d, dd, sq, BOOKWIDE, 30));
            let w = Spread { flux: 1.5, threshold: 1.5, gs: 1.5, diode: 1.5, r: 1.5, l: 1.5, drive: 1.5, ..BOOKWIDE };
            println!("      {} of 30 at 1.5x the book spreads", adder_yield(&c, d, dd, sq, w, 30));
        }
    }
}

/// Worst node margin over every core of the shared adder (both corners), plus a small mean term.
fn node_obj(base: &Circuit, d: Design, dd: Diode, sq: f64, words: &[u8]) -> f64 {
    let n = base.depth.len();
    let mut worst = f64::MAX;
    let mut sum = 0.0;
    for i in 3..n {
        PROBE.store(i, std::sync::atomic::Ordering::Relaxed);
        let c = Circuit { depth: base.depth.clone(), loops: base.loops.clone(), l: base.l.clone(), set: vec![], inputs: base.inputs.clone(), bit_of: base.bit_of.clone(), outputs: vec![i], expect: Some(node_value) };
        let m = parallel(2, |k| {
            let (o, z) = run(&c, d, Parts::Corner(if k == 0 { Corner::Slow } else { Corner::Fast }), dd, sq, words, |_| false, -9.0);
            (o, z)
        });
        let mg = m[0].0.min(m[1].0) - m[0].1.max(m[1].1);
        worst = worst.min(mg);
        sum += mg;
    }
    worst + 0.01 * sum / (n - 3) as f64
}

pub fn adder_opt() {
    let words: Vec<u8> = ADDER_WORDS[..16].to_vec();
    for (name, sq, d) in [
        ("ge", 0.9, Design { n0: 38.0, n1: 31.0, n2: 6.0, l: 60.0 }),
        ("cu0.2", 0.9, Design { n0: 29.0, n1: 31.0, n2: 6.0, l: 100.0 }),
    ] {
        let dd = diode(name);
        let base = adder(d, 10.0, 0.0, true);
        let mut t: Vec<f64> = base.loops.iter().flat_map(|lp| lp.iter().map(|&(_, n)| n.abs())).collect();
        // free parameters: every winding of loops with more than one receiver, plus all inhibit windings
        let mut free = vec![];
        let mut k = 0;
        for lp in &base.loops {
            for (j, &(_, n)) in lp.iter().enumerate() {
                if lp.len() > 2 || n < 0.0 || j == 0 && lp.len() > 2 {
                    free.push(k);
                }
                k += 1;
            }
        }
        let mut best = node_obj(&with_turns(&base, &t), d, dd, sq, &words);
        println!("\n== {name}: {} free windings, start worst-node margin {best:.3} ==", free.len());
        for sweep in 0..4 {
            let mut improved = false;
            for &k in &free {
                let mut bk = (best, t[k]);
                for st in [1.0, -1.0, 3.0, -3.0, 6.0, -6.0] {
                    let v = (t[k] + st).max(1.0);
                    let mut u = t.clone();
                    u[k] = v;
                    let m = node_obj(&with_turns(&base, &u), d, dd, sq, &words);
                    if m > bk.0 + 1e-6 {
                        bk = (m, v);
                    }
                }
                if bk.1 != t[k] {
                    t[k] = bk.1;
                    best = bk.0;
                    improved = true;
                }
            }
            println!("sweep {sweep}: worst-node margin {best:.3}");
            if best >= 0.9 || !improved {
                break;
            }
        }
        let c = with_turns(&base, &t);
        for (i, lp) in c.loops.iter().enumerate() {
            println!("loop {i}: {:?}", lp);
        }
        let m = adder_obj(&c, d, dd, sq);
        println!("output corner margin on full words: {m:.3}");
        if m >= 0.5 {
            println!("{} of 30 random builds at book spreads", adder_yield(&c, d, dd, sq, BOOKWIDE, 30));
            let w = Spread { flux: 1.5, threshold: 1.5, gs: 1.5, diode: 1.5, r: 1.5, l: 1.5, drive: 1.5, ..BOOKWIDE };
            println!("{} of 30 at 1.5x book spreads", adder_yield(&c, d, dd, sq, w, 30));
        }
    }
}

pub fn adder_buf() {
    let (n, _, _) = full_adder_buf();
    let fan: Vec<usize> = n.cons.iter().map(|c| c.len()).filter(|&k| k > 1).collect();
    println!("buffered adder: {} cores, depth {}, fan-outs above 1: {:?}", n.depth.len(), n.depth.iter().max().unwrap(), fan);
    std::fs::write("adder_buf.svg", adder_svg(&n)).unwrap();
    for (name, sq) in [("ge", 0.9), ("cu0.2", 0.9)] {
        let dd = diode(name);
        let mut cases = vec![];
        for n0 in [22.0, 26.0, 29.0] {
            for l in [40.0, 60.0] {
                for n1 in [31.0] {
                    for extra in [0.0] {
                        for ni in [6.0, 8.0] {
                            cases.push((Design { n0, n1, n2: 6.0, l }, extra, ni));
                        }
                    }
                }
            }
        }
        let m = parallel(cases.len(), |i| {
            let (d, e, ni) = cases[i];
            let (n, s, c) = full_adder_buf();
            adder_obj(&adder_from(n, s, c, d, ni, e), d, dd, sq)
        });
        let mut idx: Vec<usize> = (0..cases.len()).collect();
        idx.sort_by(|&a, &b| m[b].total_cmp(&m[a]));
        println!("\n== {name} S={sq}: {} of {} pass at 0.5 ==", m.iter().filter(|&&x| x >= 0.5).count(), cases.len());
        for &i in idx.iter().take(4) {
            let (d, e, ni) = cases[i];
            println!("N0={} N1={} N2=6 L={} extra {e} Ni={ni}: corner margin {:.3}", d.n0, d.n1, d.l, m[i]);
        }
        let (d, e, ni) = cases[idx[0]];
        if m[idx[0]] >= 0.5 {
            let (n, s, cc) = full_adder_buf();
            let c = adder_from(n, s, cc, d, ni, e);
            println!("best: {} of 30 random builds at book spreads", adder_yield(&c, d, dd, sq, BOOKWIDE, 30));
            let w = Spread { flux: 1.5, threshold: 1.5, gs: 1.5, diode: 1.5, r: 1.5, l: 1.5, drive: 1.5, ..BOOKWIDE };
            println!("      {} of 30 at 1.5x the book spreads", adder_yield(&c, d, dd, sq, w, 30));
        }
    }
}

/// Scan of small-turn designs for the buffered adder with scaled cores (env DEMO_KPHI, DEMO_KF, DEMO_KGS; DEMO_DIODES=ge,cu0.2).
/// n0 is the clock mmf in units of 0.1125 At (so n0 = 29 means 3.26 At); the sim does not need the real clock turns.
pub fn demo_scan() {
    let diodes = std::env::var("DEMO_DIODES").unwrap_or("ge".into());
    for name in diodes.split(',') {
        let dd = diode(name);
        let mut cases = vec![];
        let list = |k: &str, d: &[f64]| -> Vec<f64> { std::env::var(k).ok().map(|v| v.split(',').filter_map(|t| t.parse().ok()).collect()).unwrap_or(d.to_vec()) };
        let (g0, g1, g2, gl) = (list("DEMO_N0", &[15.0, 29.0, 50.0]), list("DEMO_N1", &[1.0, 2.0, 3.0, 4.0, 6.0, 10.0]), list("DEMO_N2", &[1.0, 2.0, 3.0]), list("DEMO_L", &[1.0, 5.0, 20.0]));
        let dni = list("DEMO_NIX", &[0.0, 1.0]);
        for &n0 in &g0 {
            for &n1 in &g1 {
                for &n2 in &g2 {
                    for &x in &dni {
                        for &l in &gl {
                            cases.push((Design { n0, n1, n2, l }, n2 + x));
                        }
                    }
                }
            }
        }
        let m = parallel(cases.len(), |i| {
            let (d, ni) = cases[i];
            let (n, s, c) = full_adder_buf();
            adder_obj(&adder_from(n, s, c, d, ni, 0.0), d, dd, 0.9)
        });
        let mut idx: Vec<usize> = (0..cases.len()).collect();
        idx.sort_by(|&a, &b| m[b].total_cmp(&m[a]));
        println!("== {name}: {} of {} pass at 0.5 ==", m.iter().filter(|&&x| x >= 0.5).count(), cases.len());
        for &i in idx.iter().take(8) {
            let (d, ni) = cases[i];
            println!("clock mmf {:.2} At N1={} N2={} Ni={ni} L={}: corner margin {:.3}", d.n0 * 0.1125, d.n1, d.n2, d.l, m[i]);
        }
        let (d, ni) = cases[idx[0]];
        if m[idx[0]] >= 0.5 {
            let (n, s, cc) = full_adder_buf();
            let c = adder_from(n, s, cc, d, ni, 0.0);
            println!("best: {} of 30 random builds at book spreads", adder_yield(&c, d, dd, 0.9, BOOKWIDE, 30));
            let w = Spread { flux: 1.5, threshold: 1.5, gs: 1.5, diode: 1.5, r: 1.5, l: 1.5, drive: 1.5, ..BOOKWIDE };
            println!("      {} of 30 at 1.5x the book spreads", adder_yield(&c, d, dd, 0.9, w, 30));
        }
    }
}

pub fn adder_buf_debug() {
    BUFMODE.store(true, std::sync::atomic::Ordering::Relaxed);
    let d = Design { n0: 29.0, n1: 31.0, n2: 6.0, l: 60.0 };
    let dd = diode("cu0.2");
    let (n, s, c) = full_adder_buf();
    let base = adder_from(n, s, c, d, 10.0, 0.0);
    let (n, _, _) = full_adder_buf();
    for i in 3..n.depth.len() {
        PROBE.store(i, std::sync::atomic::Ordering::Relaxed);
        let c = Circuit { depth: base.depth.clone(), loops: base.loops.clone(), l: base.l.clone(), set: vec![], inputs: base.inputs.clone(), bit_of: base.bit_of.clone(), outputs: vec![i], expect: Some(node_value) };
        let m = parallel(2, |k| run(&c, d, Parts::Corner(if k == 0 { Corner::Slow } else { Corner::Fast }), dd, 0.9, &ADDER_WORDS, |_| false, -9.0));
        println!("{:>6} depth {} fanout {} ({}): slow ONE {:.2} ZERO {:.2} | fast ONE {:.2} ZERO {:.2}", n.name[i], n.depth[i], n.cons[i].len(), n.cons[i].iter().map(|&(_, r)| if r { "inh" } else { "+" }).collect::<Vec<_>>().join(","), m[0].0, m[0].1, m[1].0, m[1].1);
    }
}

// ---------------------------------------------------------------- memory cell

/// One-bit ring memory: G1 = OR(G2, S), G2 = G1 and not R. Two cores, one clock cycle per trip round the ring.
pub fn memory_cell(d: Design, ni: f64) -> Circuit {
    Circuit {
        depth: vec![2, 3, 3, 2],
        loops: vec![
            vec![(0, d.n1), (1, d.n2)],
            vec![(1, d.n1), (0, d.n2)],
            vec![(2, d.n1), (0, d.n2)],
            vec![(3, d.n1), (1, -ni)],
        ],
        l: vec![d.l; 4],
        set: vec![],
        inputs: vec![2, 3],
        bit_of: vec![0, 1],
        outputs: vec![0],
        expect: Some(|w, _| (w >> 2) & 1 == 1),
    }
}

/// Words: bit0 = set, bit1 = reset, bit2 = bit expected in the ring after this cycle.
pub fn memory_words() -> Vec<u8> {
    let mut rng = Rng(0x1234_5678_9abc_def1);
    let mut v = vec![];
    let mut bit = false;
    let mut push = |v: &mut Vec<u8>, op: u8, bit: &mut bool| {
        if op == 1 { *bit = true; }
        if op == 2 { *bit = false; }
        v.push(op | ((*bit as u8) << 2));
    };
    for _ in 0..100 {
        let r = rng.unit() * 0.5 + 0.5;
        let op = if r < 0.6 { 0 } else if r < 0.8 { 1 } else { 2 };
        push(&mut v, op, &mut bit);
    }
    push(&mut v, 1, &mut bit);
    for _ in 0..300 { push(&mut v, 0, &mut bit); }
    push(&mut v, 2, &mut bit);
    for _ in 0..300 { push(&mut v, 0, &mut bit); }
    v
}

fn mem_margin(c: &Circuit, d: Design, dd: Diode, sq: f64, words: &[u8]) -> f64 {
    let f = |p| run(c, d, p, dd, sq, words, |_| false, -9.0);
    let (o, z) = f(Parts::Corner(Corner::Slow));
    let (o2, z2) = f(Parts::Corner(Corner::Fast));
    o.min(o2) - z.max(z2)
}

pub fn memory_report() {
    let words = memory_words();
    println!("memory cell: 4 cores (2 in the ring, 2 input cores), {} cycles per test", words.len());
    for (name, sq) in [("ge", 0.9), ("cu0.2", 0.9)] {
        let dd = diode(name);
        let mut cases = vec![];
        for n0 in [22.0, 26.0, 29.0, 38.0] {
            for l in [40.0, 60.0, 100.0] {
                for ni in [6.0, 8.0, 10.0] {
                    cases.push((Design { n0, n1: 31.0, n2: 6.0, l }, ni));
                }
            }
        }
        let m = parallel(cases.len(), |i| {
            let (d, ni) = cases[i];
            mem_margin(&memory_cell(d, ni), d, dd, sq, &words)
        });
        let mut idx: Vec<usize> = (0..cases.len()).collect();
        idx.sort_by(|&a, &b| m[b].total_cmp(&m[a]));
        println!("\n== {name} S={sq}: {} of {} pass at 0.5 ==", m.iter().filter(|&&x| x >= 0.5).count(), cases.len());
        for &i in idx.iter().take(5) {
            let (d, ni) = cases[i];
            println!("N0={} N1=31 N2=6 L={} Ni={ni}: corner margin {:.3}", d.n0, d.l, m[i]);
        }
        let (d, ni) = cases[idx[0]];
        if m[idx[0]] >= 0.5 {
            let c = memory_cell(d, ni);
            let y = |w| parallel(30, |s| {
                let (o, z) = run(&c, d, Parts::Random(s as u64 + 1, w), dd, sq, &words, |_| false, 0.5);
                (o - z >= 0.5) as usize
            }).into_iter().sum::<usize>();
            println!("best: {} of 30 random builds at book spreads", y(BOOKWIDE));
            let w = Spread { flux: 1.5, threshold: 1.5, gs: 1.5, diode: 1.5, r: 1.5, l: 1.5, drive: 1.5, ..BOOKWIDE };
            println!("      {} of 30 at 1.5x the book spreads", y(w));
        }
    }
}

// ---------------------------------------------------------------- one-bit register

/// Write-enabled register bit: R = W and not D, S = W and D = W and not R (inhibit gates),
/// ring G1/G2 as in `memory_cell`, plus a reader core Q fed by the ring (fan-out 2 on G1's loop) and a next-stage core Z.
/// bit0 = D, bit1 = W. Inputs are duplicated so no input loop has two receivers.
pub fn register_bit(d: Design, ni: f64, n1_fan: f64) -> Circuit {
    // cores: 0 G1(4) 1 G2(3) 2 Q(3) 3 Z(4) 4 Ra(2) 5 Rb(2) 6 S(3) 7 W3'(2)
    //        8 W1 9 D1 10 W2 11 D2 12 W3 (inputs, depth 1)
    Circuit {
        depth: vec![4, 3, 3, 4, 2, 2, 3, 2, 1, 1, 1, 1, 1],
        loops: vec![
            vec![(0, n1_fan), (1, d.n2), (2, d.n2)],
            vec![(1, d.n1), (0, d.n2)],
            vec![(2, d.n1), (3, d.n2)],
            vec![(4, d.n1), (1, -ni)],
            vec![(5, d.n1), (6, -ni)],
            vec![(6, d.n1), (0, d.n2)],
            vec![(7, d.n1), (6, d.n2)],
            vec![(8, d.n1), (4, d.n2)],
            vec![(9, d.n1), (4, -ni)],
            vec![(10, d.n1), (5, d.n2)],
            vec![(11, d.n1), (5, -ni)],
            vec![(12, d.n1), (7, d.n2)],
        ],
        l: vec![d.l; 12],
        set: vec![],
        inputs: vec![8, 9, 10, 11, 12],
        bit_of: vec![1, 0, 1, 0, 1],
        outputs: vec![2],
        expect: Some(|w, _| (w >> 2) & 1 == 1),
    }
}

/// bit0 = D, bit1 = W, bit2 = bit read from the ring in this cycle (the state before this word's write),
/// bit3/bit4 = clock stopped before the even / odd phase of this cycle.
pub fn register_words(idle: bool) -> Vec<u8> {
    let mut rng = Rng(0x0fed_cba9_8765_4321);
    let mut v: Vec<u8> = vec![];
    let mut state = false;
    let mut push = |v: &mut Vec<u8>, dbit: u8, wbit: u8, state: &mut bool, flags: u8| {
        v.push(dbit | (wbit << 1) | ((*state as u8) << 2) | flags);
        if wbit == 1 {
            *state = dbit == 1;
        }
    };
    for _ in 0..120 {
        let r = rng.unit() * 0.5 + 0.5;
        let (dbit, wbit) = if r < 0.35 { (if rng.unit() > 0.0 { 1 } else { 0 }, 0) } else if r < 0.7 { (1, 1) } else { (0, 1) };
        push(&mut v, dbit, wbit, &mut state, 0);
    }
    for (dbit, _) in [(1u8, 0), (0u8, 0)] {
        push(&mut v, dbit, 1, &mut state, 0);
        for i in 0..200 {
            let flags = if idle { if i % 7 == 0 { 8 } else if i % 7 == 3 { 16 } else { 0 } } else { 0 };
            push(&mut v, 1 - dbit, 0, &mut state, flags); // data input is the opposite bit but W = 0
        }
    }
    for _ in 0..4 {
        push(&mut v, 0, 0, &mut state, 0);
    }
    v
}

pub fn register_report() {
    // 1) the ring alone, with clock stops
    {
        let mut words = memory_words();
        for i in 101..words.len() {
            if i % 7 == 0 { words[i] |= 8; } else if i % 7 == 3 { words[i] |= 16; }
        }
        println!("ring cell with clock stops (before even and before odd phase): ");
        for (name, d, ni, sq) in [("ge", Design { n0: 38.0, n1: 31.0, n2: 6.0, l: 40.0 }, 8.0, 0.9), ("cu0.2", Design { n0: 29.0, n1: 31.0, n2: 6.0, l: 60.0 }, 8.0, 0.9)] {
            let m = mem_margin(&memory_cell(d, ni), d, diode(name), sq, &words);
            println!("  {name}: corner margin {m:.3}");
        }
    }
    // 2) the whole register bit
    let words = register_words(true);
    println!("\nregister bit: 13 cores (5 inputs, 8 others), {} cycles", words.len());
    for (name, sq) in [("ge", 0.9), ("cu0.2", 0.9)] {
        let dd = diode(name);
        let mut cases = vec![];
        for n0 in [26.0, 29.0, 38.0] {
            for l in [40.0, 60.0, 100.0] {
                for fan in [31.0, 36.0, 40.0] {
                    cases.push((Design { n0, n1: 31.0, n2: 6.0, l }, 8.0, fan));
                }
            }
        }
        let m = parallel(cases.len(), |i| {
            let (d, ni, fan) = cases[i];
            mem_margin(&register_bit(d, ni, fan), d, dd, sq, &words)
        });
        let mut idx: Vec<usize> = (0..cases.len()).collect();
        idx.sort_by(|&a, &b| m[b].total_cmp(&m[a]));
        println!("\n== {name} S={sq}: {} of {} pass at 0.5 ==", m.iter().filter(|&&x| x >= 0.5).count(), cases.len());
        for &i in idx.iter().take(5) {
            let (d, ni, fan) = cases[i];
            println!("N0={} N1=31 N2=6 L={} Ni={ni} G1 loop turns {fan}: corner margin {:.3}", d.n0, d.l, m[i]);
        }
        let (d, ni, fan) = cases[idx[0]];
        if m[idx[0]] >= 0.5 {
            let c = register_bit(d, ni, fan);
            let y = |w| parallel(30, |s| {
                let (o, z) = run(&c, d, Parts::Random(s as u64 + 1, w), dd, sq, &words, |_| false, 0.5);
                (o - z >= 0.5) as usize
            }).into_iter().sum::<usize>();
            println!("best: {} of 30 random builds at book spreads", y(BOOKWIDE));
            let w = Spread { flux: 1.5, threshold: 1.5, gs: 1.5, diode: 1.5, r: 1.5, l: 1.5, drive: 1.5, ..BOOKWIDE };
            println!("      {} of 30 at 1.5x the book spreads", y(w));
        }
    }
}

/// Clock waveform study: trapezoid pulse (12 us) against a half-sine (14 us) of the same peak, versus drive amplitude.
pub fn clock_shape() {
    let nw: usize = std::env::var("CLOCK_WORDS").ok().and_then(|v| v.parse().ok()).unwrap_or(140);
    if let Ok(v) = std::env::var("CLOCK_PHASE") {
        PHASE_BITS.store(v.parse::<f64>().unwrap().to_bits(), std::sync::atomic::Ordering::Relaxed);
    }
    let only_sine = std::env::var("CLOCK_SINE").is_ok();
    let words: Vec<u8> = register_words(true)[..nw].to_vec();
    let n0s: Vec<f64> = match std::env::var("CLOCK_N0") {
        Ok(v) => v.split(',').map(|x| x.parse().unwrap()).collect(),
        Err(_) => vec![14.0, 18.0, 22.0, 26.0, 29.0, 34.0, 38.0, 44.0, 50.0, 60.0, 70.0, 85.0],
    };
    for sine in [false, true] {
        if only_sine && !sine { continue; }
        SINE.store(sine, std::sync::atomic::Ordering::Relaxed);
        for (name, l) in [("ge", 60.0), ("cu0.2", 60.0)] {
            let dd = diode(name);
            let m = parallel(n0s.len(), |i| {
                let d = Design { n0: n0s[i], n1: 31.0, n2: 6.0, l };
                mem_margin(&register_bit(d, 8.0, 31.0), d, dd, 0.9, &words)
            });
            let s: Vec<String> = n0s.iter().zip(&m).map(|(n, x)| format!("{n}:{x:.2}")).collect();
            println!("{} {name} peak N0 -> margin: {}", if sine { "half-sine" } else { "trapezoid" }, s.join("  "));
        }
    }
}

/// Slower clock: same drive current, longer phase.
pub fn clock_speed() {
    let words: Vec<u8> = register_words(true)[..60].to_vec();
    for ph in [14.0f64, 28.0, 56.0, 112.0] {
        PHASE_BITS.store(ph.to_bits(), std::sync::atomic::Ordering::Relaxed);
        for (sine, name, n0) in [(false, "ge", 32.0), (false, "cu0.2", 32.0), (true, "ge", 70.0), (true, "cu0.2", 65.0)] {
            SINE.store(sine, std::sync::atomic::Ordering::Relaxed);
            let d = Design { n0, n1: 31.0, n2: 6.0, l: 60.0 };
            let m = mem_margin(&register_bit(d, 8.0, 31.0), d, diode(name), 0.9, &words);
            println!("phase {ph} us ({:.1} kHz two-phase): {} {name} N0={n0}: margin {m:.2}", 1000.0 / (2.0 * ph), if sine { "half-sine" } else { "trapezoid" });
        }
    }
}

/// Half-sine tank source behind inductance Ls feeding the real core strings.
pub fn clock_drive() {
    let nw: usize = std::env::var("CLOCK_WORDS").ok().and_then(|v| v.parse().ok()).unwrap_or(60);
    let words: Vec<u8> = register_words(true)[..nw].to_vec();
    PHASE_BITS.store(28.0f64.to_bits(), std::sync::atomic::Ordering::Relaxed);
    SINE.store(true, std::sync::atomic::Ordering::Relaxed);
    let lss: Vec<f64> = match std::env::var("CLOCK_LS") {
        Ok(v) => v.split(',').map(|x| x.parse().unwrap()).collect(),
        Err(_) => vec![30.0, 100.0, 300.0, 1000.0, 3000.0, 10000.0],
    };
    if let Ok(v) = std::env::var("CLOCK_M") {
        DRIVE_M.store(v.parse::<f64>().unwrap().to_bits(), std::sync::atomic::Ordering::Relaxed);
    }
    for (name, n0) in [("ge", 170.0), ("cu0.2", 130.0)] {
        let dd = diode(name);
        let m = parallel(lss.len(), |i| {
            // each thread sets the statics; run both settings in sequence to keep it simple
            let _ = i;
            0.0
        });
        let _ = m;
        let mut out = vec![];
        for &ls in &lss {
            DRIVE_LS.store(ls.to_bits(), std::sync::atomic::Ordering::Relaxed);
            let d = Design { n0, n1: 31.0, n2: 6.0, l: 60.0 };
            out.push(mem_margin(&register_bit(d, 8.0, 31.0), d, dd, 0.9, &words));
        }
        DRIVE_LS.store(0, std::sync::atomic::Ordering::Relaxed);
        let ideal = { let d = Design { n0, n1: 31.0, n2: 6.0, l: 60.0 }; mem_margin(&register_bit(d, 8.0, 31.0), d, dd, 0.9, &words) };
        let s: Vec<String> = lss.iter().zip(&out).map(|(l, x)| format!("{l}uH:{x:.2}")).collect();
        println!("{name} N0={n0} (I0={:.2} A) phase 28 us: ideal source {ideal:.2}; source inductance -> margin: {}", mid(3) * n0 / 29.0, s.join("  "));
    }
}

/// Core material study: a slower material (thicker tape, larger Gs) needs a slower clock.
/// Buffered adder, corner margin, Gs scaled by k with the phase length scaled by k.
pub fn core_material() {
    for k in [1.0f64, 2.0, 4.0, 8.0, 16.0] {
        GS_SCALE.store(k.to_bits(), std::sync::atomic::Ordering::Relaxed);
        PHASE_BITS.store((14.0 * k).to_bits(), std::sync::atomic::Ordering::Relaxed);
        for name in ["ge", "cu0.2"] {
            let dd = diode(name);
            let mut cases = vec![];
            for n0 in [22.0, 26.0, 29.0, 34.0, 40.0] {
                for l in [60.0, 60.0 * k] {
                    cases.push(Design { n0, n1: 31.0, n2: 6.0, l });
                }
            }
            let m = parallel(cases.len(), |i| {
                let d = cases[i];
                let (n, s, c) = full_adder_buf();
                adder_obj(&adder_from(n, s, c, d, 8.0, 0.0), d, dd, 0.9)
            });
            let mut idx: Vec<usize> = (0..cases.len()).collect();
            idx.sort_by(|&a, &b| m[b].total_cmp(&m[a]));
            let d = cases[idx[0]];
            println!("Gs x{k} phase {} us ({:.1} kHz) {name}: best margin {:.2} at N0={} L={}; {} of {} designs pass", 14.0 * k, 1000.0 / (28.0 * k), m[idx[0]], d.n0, d.l, m.iter().filter(|&&x| x >= 0.5).count(), m.len());
        }
    }
}

/// As core_material, but the windings are scaled up with the slower material: N1, N2, Ni by k
/// (the emf per turn falls as 1/k, so the turns must rise to stay above the diode drop).
pub fn core_material_turns() {
    for k in [2.0f64, 4.0, 8.0] {
        GS_SCALE.store(k.to_bits(), std::sync::atomic::Ordering::Relaxed);
        PHASE_BITS.store((14.0 * k).to_bits(), std::sync::atomic::Ordering::Relaxed);
        for name in ["ge", "cu0.2"] {
            let dd = diode(name);
            let mut cases = vec![];
            for n0m in [1.0, k] {
                for n0 in [26.0, 34.0, 44.0] {
                    for l in [60.0, 60.0 * k] {
                        cases.push((Design { n0: n0 * n0m, n1: 31.0 * k, n2: 6.0 * k, l }, 8.0 * k));
                    }
                }
            }
            let m = parallel(cases.len(), |i| {
                let (d, ni) = cases[i];
                let (n, s, c) = full_adder_buf();
                adder_obj(&adder_from(n, s, c, d, ni, 0.0), d, dd, 0.9)
            });
            let mut idx: Vec<usize> = (0..cases.len()).collect();
            idx.sort_by(|&a, &b| m[b].total_cmp(&m[a]));
            let (d, _) = cases[idx[0]];
            println!("Gs x{k} phase {} us ({:.1} kHz) {name}, turns x{k}: best margin {:.2} at N0={} N1={} N2={} L={}; {} of {} designs pass", 14.0 * k, 1000.0 / (28.0 * k), m[idx[0]], d.n0, d.n1, d.n2, d.l, m.iter().filter(|&&x| x >= 0.5).count(), m.len());
        }
    }
}

/// Slower material, compensated by more drive: Gs x k, original turns, drive N0 swept up to ~k x the book's,
/// at the book's phase (14 us) and at k x 14 us.
pub fn core_material_drive() {
    for k in [2.0f64, 4.0, 8.0] {
        GS_SCALE.store(k.to_bits(), std::sync::atomic::Ordering::Relaxed);
        for ph in [14.0, 14.0 * k] {
            PHASE_BITS.store(ph.to_bits(), std::sync::atomic::Ordering::Relaxed);
            for name in ["ge", "cu0.2"] {
                let dd = diode(name);
                let n0s = [26.0, 40.0, 60.0, 90.0, 130.0, 200.0];
                let m = parallel(n0s.len(), |i| {
                    let d = Design { n0: n0s[i], n1: 31.0, n2: 6.0, l: 60.0 };
                    let (n, s, c) = full_adder_buf();
                    adder_obj(&adder_from(n, s, c, d, 8.0, 0.0), d, dd, 0.9)
                });
                let s: Vec<String> = n0s.iter().zip(&m).map(|(n, x)| format!("{n}:{x:.2}")).collect();
                println!("Gs x{k} phase {ph} us {name}: N0 -> margin  {}", s.join("  "));
            }
        }
    }
}

/// Poorer squareness (a cheaper tape or a bad ferrite): buffered adder corner margin versus S.
pub fn core_squareness() {
    GS_SCALE.store(1.0f64.to_bits(), std::sync::atomic::Ordering::Relaxed);
    PHASE_BITS.store(14.0f64.to_bits(), std::sync::atomic::Ordering::Relaxed);
    for name in ["ge", "cu0.2"] {
        let dd = diode(name);
        let sqs = [0.95, 0.9, 0.85, 0.8, 0.7, 0.6];
        let n0s = [22.0, 26.0, 29.0, 34.0];
        let m = parallel(sqs.len() * n0s.len(), |i| {
            let (sq, n0) = (sqs[i / n0s.len()], n0s[i % n0s.len()]);
            let d = Design { n0, n1: 31.0, n2: 6.0, l: 60.0 };
            let (n, s, c) = full_adder_buf();
            adder_obj(&adder_from(n, s, c, d, 8.0, 0.0), d, dd, sq)
        });
        for (j, sq) in sqs.iter().enumerate() {
            let row = &m[j * n0s.len()..(j + 1) * n0s.len()];
            let best = row.iter().cloned().fold(f64::MIN, f64::max);
            println!("{name} squareness S={sq}: margins at N0 {:?} = {:?}; best {best:.2}", n0s, row.iter().map(|x| (x * 100.0).round() / 100.0).collect::<Vec<_>>());
        }
    }
}

/// Failure probability of one gate vs spread scale: many random builds (GATETAIL_N, default 4000).
pub fn gatetail() {
    let n: usize = std::env::var("GATETAIL_N").ok().and_then(|v| v.parse().ok()).unwrap_or(4000);
    let base = Design { n0: 22.0, n1: 31.0, n2: 6.0, l: 40.0 };
    for (name, sq) in [("ge", 0.9), ("cu0.2", 0.9)] {
        let dd = diode(name);
        for g in gates(base) {
            if let Ok(only) = std::env::var("GATETAIL_GATE") { if only != g.0 { continue; } }
            print!("{name:<6} {:<8}", g.0);
            let xs: Vec<f64> = match std::env::var("GATETAIL_X") { Ok(v) => v.split(',').filter_map(|t| t.parse().ok()).collect(), Err(_) => vec![1.0, 1.5, 2.0, 2.5] };
            for x in xs {
                let sp = spread(x, name != "ge");
                let (_, c, words, logic) = &g;
                let bad: usize = parallel(n, |s| {
                    let (o, z) = run(c, base, Parts::Random(s as u64 + 1, sp), dd, sq, words, *logic, 0.5);
                    (o - z < 0.5) as usize
                })
                .into_iter()
                .sum();
                print!("  x{x}: {bad}/{n}");
                use std::io::Write;
                let _ = std::io::stdout().flush();
            }
            println!();
        }
    }
}
