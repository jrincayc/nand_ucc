//! Two-phase shift register: core c drives core c+1 through loop c. Even cores
//! are read on one phase, odd cores on the other.
use super::cuox::{Diode, Disc, NOMINAL};
use super::net::{Core, Net};
use super::{BOOK, mid};

#[derive(Clone, Copy)]
pub struct Design {
    pub n0: f64,
    pub n1: f64,
    pub n2: f64,
    pub l: f64,
}

#[derive(Clone, Copy, PartialEq)]
pub enum Corner {
    /// Weak drive, lossy loop, sluggish cores: hardest for a ONE.
    Slow,
    /// Stiff drive, low loss, eager cores: hardest for a ZERO.
    Fast,
}

pub const STAGES: usize = 10;
const BITS: [u8; 20] = [1, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 1, 1, 1, 1, 0, 1, 0, 0, 1];
const DT: f64 = 0.05;
const PHASE: f64 = 14.0; // us

/// Smallest ONE and largest ZERO (fractions of full flux) seen at the last core.
/// Stops early once they are closer than `need` apart.
pub fn run(d: Design, corner: Corner, diode: Diode, squareness: f64, need: f64) -> (f64, f64) {
    let s = if corner == Corner::Slow { 1.0 } else { -1.0 };
    let core = Core {
        flux: mid(0),
        threshold: if corner == Corner::Slow { mid(1) * (1.0 + BOOK[1]) } else { 0.15 * mid(1) / 0.21 },
        gs: mid(2) * (1.0 + s * BOOK[2]),
        squareness,
    };
    let loops = (0..STAGES - 1).map(|c| vec![(c, d.n1), (c + 1, d.n2)]).collect();
    let mut net = Net::new(vec![core; STAGES], loops, diode, 1.0 + s * BOOK[4], mid(5) * (1.0 + s * BOOK[5]), d.l);
    let ip = mid(3) * (1.0 - s * BOOK[3]);
    let rise = if corner == Corner::Slow { 2.0 } else { 1.0 };
    let (mut one, mut zero) = (1.0f64, 0.0f64);
    let mut drive = [0.0; STAGES];
    // Bit b enters core 0 before phase 2b and reaches core STAGES-1 after
    // STAGES-1 further reads.
    for phase in 0..2 * BITS.len() + STAGES - 2 {
        if phase % 2 == 0 && phase / 2 < BITS.len() {
            net.phi[0] = BITS[phase / 2] as f64 * core.flux;
        }
        for step in 0..(PHASE / DT) as usize {
            let t = (step as f64 + 0.5) * DT;
            let pulse = (t / rise).min(1.0).min(((12.0 - t) / 1.0).max(0.0));
            for c in 0..STAGES {
                drive[c] = if c % 2 == phase % 2 { d.n0 * ip * pulse } else { 0.0 };
            }
            net.step(&drive, DT);
        }
        // the last core has just been written if the phase matches its neighbour
        let k = STAGES - 1;
        if phase % 2 == (k - 1) % 2 && phase + 1 >= k {
            let b = (phase + 1 - k) / 2;
            if b < BITS.len() {
                let x = net.phi[k] / core.flux;
                if BITS[b] == 1 {
                    one = one.min(x);
                } else {
                    zero = zero.max(x);
                }
                if one - zero < need {
                    break;
                }
            }
        }
    }
    (one, zero)
}

/// Worst-corner separation between the smallest ONE and the largest ZERO.
pub fn margin(d: Design, diode: Diode, squareness: f64, need: f64) -> f64 {
    let (o, z) = run(d, Corner::Slow, diode, squareness, need);
    if o - z < need {
        return o - z;
    }
    let (o2, z2) = run(d, Corner::Fast, diode, squareness, need);
    o.min(o2) - z.max(z2)
}

/// Search the winding and inductance grid; returns passing designs, best first.
pub fn search(diode: Diode, squareness: f64) -> Vec<(f64, Design)> {
    let mut all = Vec::new();
    for n1 in [12.0, 18.0, 24.0, 31.0, 40.0] {
        for n2 in [3.0, 4.0, 6.0, 8.0, 12.0] {
            for n0 in [16.0, 22.0, 29.0, 38.0, 48.0] {
                for l in [0.0, 10.0, 25.0] {
                    all.push(Design { n0, n1, n2, l });
                }
            }
        }
    }
    let threads = std::thread::available_parallelism().map_or(2, |n| n.get());
    let mut found: Vec<(f64, Design)> = std::thread::scope(|scope| {
        let handles: Vec<_> = (0..threads)
            .map(|t| {
                let all = &all;
                scope.spawn(move || {
                    all.iter()
                        .skip(t)
                        .step_by(threads)
                        .map(|&d| (margin(d, diode, squareness, 0.5), d))
                        .filter(|p| p.0 >= 0.5)
                        .collect::<Vec<_>>()
                })
            })
            .collect();
        handles.into_iter().flat_map(|h| h.join().unwrap()).collect()
    });
    found.sort_by(|a, b| b.0.total_cmp(&a.0).then(a.1.n0.total_cmp(&b.1.n0)));
    found
}

/// `discs` identical discs in series.
fn stack(area: f64, discs: f64) -> Diode {
    let d = Disc { area, ..NOMINAL };
    Diode::Cuox(Disc { vk: d.vk * discs, rs: d.rs * discs, cap: d.cap / discs, rrev: d.rrev * discs, ..d })
}

pub fn report() {
    println!("chain of {STAGES} cores; margin = smallest ONE - largest ZERO at the end, worst of both corners");
    let book = Design { n0: 29.0, n1: 31.0, n2: 4.0, l: 10.0 };
    let cases = [
        ("germanium", Diode::Germanium),
        ("cuox 0.2 cm2 x1", stack(0.2, 1.0)),
        ("cuox 0.4 cm2 x1", stack(0.4, 1.0)),
        ("cuox 0.2 cm2 x2", stack(0.2, 2.0)),
        ("cuox 0.4 cm2 x2", stack(0.4, 2.0)),
        ("cuox 0.65 cm2 x2", stack(0.65, 2.0)),
        ("cuox 0.4 cm2 x3", stack(0.4, 3.0)),
    ];
    for sq in [0.9, 0.8] {
        println!("\n== squareness {sq} ==");
        for (name, d) in cases {
            let found = search(d, sq);
            let b = margin(book, d, sq, -9.0);
            print!("{name:<18} book turns L=10: {b:>6.3} | {:>3} of 375 pass", found.len());
            if let Some((m, x)) = found.first() {
                print!("; best {m:.3} at N0={} N1={} N2={} L={}", x.n0, x.n1, x.n2, x.l);
            }
            println!();
        }
    }
}

/// Book's one-into-two transfer (slow corner) run on the network solver.
pub fn check_solver() {
    let a = Core { flux: mid(0) * (1.0 - BOOK[0]), threshold: mid(1) * (1.0 + BOOK[1]), gs: mid(2) * (1.0 + BOOK[2]), squareness: 1.0 };
    let b = Core { flux: mid(0) * (1.0 + BOOK[0]), ..a };
    let mut net = Net::new(vec![a, b, b], vec![vec![(0, 31.0), (1, 4.0), (2, 4.0)]], Diode::Germanium, 1.0 + BOOK[4], mid(5) * (1.0 + BOOK[5]), 0.0);
    net.phi[0] = a.flux;
    let (mut t, mut start) = (0.0, None);
    while t < 20.0 && net.phi[0] > 0.0 {
        let mmf = 29.0 * mid(3) * (1.0 - BOOK[3]) * ((t + 0.01) / 2.0_f64).min(1.0);
        if mmf > a.threshold {
            start.get_or_insert(t);
        }
        net.step(&[mmf, 0.0, 0.0], 0.02);
        t += 0.02;
    }
    println!("network solver check: B written {:.3}, switching {:.2} us (first solver 1.000, 6.44)", net.phi[1] / b.flux, t - start.unwrap());
}

/// Margin of the two best copper oxide designs when things move.
pub fn robustness() {
    let designs = [(0.4, Design { n0: 48.0, n1: 31.0, n2: 3.0, l: 25.0 }), (0.2, Design { n0: 38.0, n1: 24.0, n2: 4.0, l: 25.0 })];
    for (area, d) in designs {
        println!("\nrobustness: {area} cm2, N0={} N1={} N2={} L={}", d.n0, d.n1, d.n2, d.l);
        let base = Disc { area, ..NOMINAL };
        let m = |x: Design, disc: Disc| margin(x, Diode::Cuox(disc), 0.9, -9.0);
        println!("  nominal {:.3}", m(d, base));
        for f in [0.9, 1.1] {
            println!("  drive turns x{f}: {:.3}", m(Design { n0: (d.n0 * f).round(), ..d }, base));
            println!("  inductance x{f}: {:.3}", m(Design { l: d.l * f, ..d }, base));
        }
        for f in [0.7, 1.4] {
            println!("  area x{f}: {:.3}", m(d, Disc { area: area * f, ..base }));
            println!("  knee x{f}: {:.3}", m(d, Disc { vk: base.vk * f, ..base }));
            println!("  capacitance x{f}: {:.3}", m(d, Disc { cap: base.cap * f, ..base }));
        }
        for rrev in [2000.0, 500.0, 100.0] {
            println!("  reverse {rrev} ohm cm2: {:.3}", m(d, Disc { rrev, ..base }));
        }
    }
}

/// Larger inductances than the first search, which ended at its limit.
pub fn wide(ls: &[f64]) {
    let mut all = Vec::new();
    for n1 in [12.0, 18.0, 24.0, 31.0, 40.0, 52.0] {
        for n2 in [2.0, 3.0, 4.0, 6.0, 8.0] {
            for n0 in [22.0, 29.0, 38.0, 48.0, 62.0] {
                for &l in ls {
                    all.push(Design { n0, n1, n2, l });
                }
            }
        }
    }
    for sq in [0.9, 0.8] {
        for (name, d) in [("ge", Diode::Germanium), ("cu0.2", stack(0.2, 1.0)), ("cu0.4", stack(0.4, 1.0))] {
            let found: Vec<(f64, Design)> = std::thread::scope(|scope| {
                let h: Vec<_> = (0..2)
                    .map(|t| {
                        let all = &all;
                        scope.spawn(move || {
                            all.iter().skip(t).step_by(2).map(|&x| (margin(x, d, sq, 0.5), x)).filter(|p| p.0 >= 0.5).collect::<Vec<_>>()
                        })
                    })
                    .collect();
                h.into_iter().flat_map(|h| h.join().unwrap()).collect()
            });
            println!("# {name} S={sq}: {} of {} pass", found.len(), all.len());
            for (m, x) in found {
                println!("{name} {sq} {m:.3} {} {} {} {}", x.n0, x.n1, x.n2, x.l);
            }
        }
    }
}
