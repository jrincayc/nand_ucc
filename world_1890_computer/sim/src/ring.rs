//! `sdloop ring`: the tick one-shot (strobe generator) as a ring of delay cores with one circulating ONE.
//! RING_N cores (default 26, one per clock phase, period = one tick), stage s is driven in phase s mod 2 (A even, B odd);
//! every stage has a loop (N1 turns on the sender, N2 on the receiver) into stage s+1; stages RING_TAPS (default 14,24) have a second loop
//! into a gate stand-in core (W16, W26: a receiver with N2 turns, clocked in the phase after its sender, no output loop).
//! Env as `rung2` (R2_*): R2_N0 clock units, R2_SIL diodes in series, R2_L, R2_PHASE; plus RING_PERIODS (default 200), RING_TRIALS (12), RING_W (spread scale).
//! Pass: after every phase exactly the next stage holds the token (flux >= 0.5) and every other ring core is below 0.5; the stand-in of a tapped stage is
//! ONE (>= 0.5) after that stage's phase and ZERO after every other phase.
use super::cuox::Diode;
use super::net::{Core, Net};
use super::rung2::{envf, Drv, Rng};
use super::{mid, BOOK};

const DT: f64 = 0.05;

#[derive(Clone, Copy, PartialEq)]
enum Mode { Slow, Fast, Random(u64) }

/// (worst ONE after transfer, worst ZERO, wrong phases, phases run)
fn run_ring(mode: Mode, w: f64, periods: usize) -> (f64, f64, usize, usize) {
    let (n1, n2) = (envf("R2_N1", 12.0), envf("R2_N2", 2.0));
    let (l, kd, kr, kphi) = (envf("R2_L", 70.0), envf("R2_KD", 4.8), envf("R2_KR", 1.6), envf("R2_KPHI", 14.4));
    let n0eq = envf("R2_N0", 30.0);
    let sil = envf("R2_SIL", 0.0);
    let phase_len = envf("R2_PHASE", 14.0);
    let nring = envf("RING_N", 26.0) as usize;
    let taps: Vec<usize> = std::env::var("RING_TAPS").unwrap_or("14,24".into()).split(',').filter(|x| !x.is_empty()).map(|x| x.parse().unwrap()).collect();
    let mut rng = Rng(match mode { Mode::Random(s) => s.wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1, _ => 1 });
    let mut pick = |slow: f64| match mode { Mode::Slow => slow, Mode::Fast => -slow, Mode::Random(_) => rng.u() * w };
    let ncore = nring + taps.len();
    let mut cores = vec![];
    for _ in 0..ncore {
        let flux = mid(0) * kphi * (1.0 + BOOK[0] * match mode { Mode::Random(_) => pick(0.0), _ => 0.0 });
        let threshold = match mode {
            Mode::Slow => mid(1) * (1.0 + BOOK[1]),
            Mode::Fast => 0.15 * mid(1) / 0.21,
            Mode::Random(_) => (0.185 + 0.035 * pick(0.0)) * mid(1) / 0.21,
        };
        let gs = mid(2) * (1.0 + BOOK[2] * pick(1.0));
        cores.push(Core { flux, threshold, gs, squareness: 0.9 });
    }
    let mut loops: Vec<Vec<(usize, f64)>> = vec![];
    let mut sender_of = vec![];
    for s in 0..nring { loops.push(vec![(s, n1), ((s + 1) % nring, n2)]); sender_of.push(s); }
    for (t, &s) in taps.iter().enumerate() { loops.push(vec![(s, n1), (nring + t, n2)]); sender_of.push(s); }
    let m = loops.len();
    let mut net = Net::new(cores, loops, Diode::Germanium, 1.0, mid(5), 0.0);
    for j in 0..m {
        net.k[j] = if sil > 0.0 { sil } else { kd } * (1.0 + BOOK[4] * pick(1.0));
        if sil > 0.0 { net.diode[j] = Diode::Silicon(4.0e-6 / sil); }
        net.r[j] = mid(5) * kr * (1.0 + BOOK[5] * pick(1.0));
        net.l[j] = l * (1.0 + 0.15 * pick(0.0));
    }
    let amp = n0eq * mid(3) * (1.0 + BOOK[3] * pick(-1.0));
    let rise = if mode == Mode::Fast { 1.0 } else { 2.0 };
    let ton = envf("R2_TON", phase_len - 2.0);
    net.phi[0] = net.cores[0].flux;                      // the token
    let mut drv = Drv::new();
    let mut drive = vec![0.0; ncore];
    let (mut w1, mut w0, mut wrong, mut phases) = (1.0f64, 0.0f64, 0usize, 0usize);
    for p in 0..periods * nring {
        let stage = p % nring;                           // the stage that holds the token and is driven now
        let a_phase = stage % 2 == 0;
        // cores driven in this phase: ring stages of this parity, and stand-ins of the other parity (they read nothing, no output loop)
        drv.reset();
        for step in 0..(phase_len / DT) as usize {
            let t = (step as f64 + 0.5) * DT;
            let pulse = (t / rise).min(1.0).min((ton - t).max(0.0));
            let mm = drv.mmf(amp * pulse);
            for c in 0..ncore {
                let in_a = if c < nring { c % 2 == 0 } else { taps[c - nring] % 2 == 1 };   // stand-in is driven in the phase after its sender
                drive[c] = if in_a == a_phase { mm } else { 0.0 };
            }
            let before = net.phi.clone();
            net.step(&drive, DT);
            drv.after((0..ncore).filter(|&c| drive[c] > 0.0).map(|c| before[c] - net.phi[c]).sum::<f64>());
        }
        phases += 1;
        let next = (stage + 1) % nring;
        // after this phase: next stage holds the token; every other ring core and stand-in is ZERO except the stand-in of the stage just driven
        for c in 0..ncore {
            let f = net.phi[c] / net.cores[c].flux;
            let want_one = c == next || (c >= nring && taps[c - nring] == stage);
            if want_one { w1 = w1.min(f); if f < 0.5 { wrong += 1; } } else { w0 = w0.max(f); if f > 0.5 { wrong += 1; } }
        }
        if std::env::var("RING_DEBUG").is_ok() && p < 3 * nring && wrong > 0 { println!("    phase {p} stage {stage}: {:?}", (0..ncore).map(|c| (net.phi[c] / net.cores[c].flux * 100.0).round() / 100.0).collect::<Vec<_>>()); }
    }
    (w1, w0, wrong, phases)
}

pub fn run() {
    let periods = envf("RING_PERIODS", 200.0) as usize;
    let trials = envf("RING_TRIALS", 12.0) as u64;
    let w = envf("RING_W", 1.0);
    println!("tick one-shot ring: {} cores, {periods} periods per run, N0eq {} sil {} L {}", envf("RING_N", 26.0), envf("R2_N0", 30.0), envf("R2_SIL", 0.0), envf("R2_L", 70.0));
    for (nm, md) in [("slow corner", Mode::Slow), ("fast corner", Mode::Fast)] {
        let (o, z, wr, ph) = run_ring(md, 1.0, periods);
        println!("  {nm}: worst ONE {o:.2}, worst ZERO {z:.2}, wrong core-phases {wr} in {ph} phases");
    }
    let (mut good, mut mo, mut mz) = (0, 1.0f64, 0.0f64);
    for s in 0..trials { let (o, z, wr, _) = run_ring(Mode::Random(s + 1), w, periods); if wr == 0 { good += 1; } mo = mo.min(o); mz = mz.max(z); }
    println!("random builds at {w}x book spreads: {good} of {trials} circulate the token correctly for {periods} periods (worst ONE {mo:.2}, worst ZERO {mz:.2})");
}
