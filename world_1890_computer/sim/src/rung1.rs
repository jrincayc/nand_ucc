//! `sdloop rung1`: the register bit (rung 1) as built, run for many cycles. Cores LD, D (switch-written inputs), Q (the stored bit), O, R.
//! Q' = (Q or LD) and not (LD and not D): O = OR(Q, LD), R = inh(LD, D), Q = inh(O, R). Clock A reads LD, D, Q; clock B reads O, R and writes Q.
//! Env: as `rung2` (R2_*), plus R1_CYCLES (default 300), R1_SEED. Cycle = clock A phase then clock B phase; the next word is written during clock B.
use super::cuox::Diode;
use super::net::{Core, Net};
use super::rung2::{envf, Drv, Rng};
use super::{mid, BOOK};

const DT: f64 = 0.05;
const LD: usize = 0; const D: usize = 1; const Q: usize = 2; const O: usize = 3; const R: usize = 4;
const A_STRING: [usize; 3] = [LD, D, Q];

#[derive(Clone, Copy, PartialEq)]
enum Mode { Slow, Fast, Random(u64) }

/// Returns (worst ONE of Q at the end of each cycle, worst ZERO, number of wrong cycles, cycles run)
fn run_seq(mode: Mode, w: f64, cycles: usize, seed: u64) -> (f64, f64, usize) {
    let (n0eq, n1, n2, ni) = (envf("R2_N0", 30.0), envf("R2_N1", 12.0), envf("R2_N2", 2.0), envf("R2_NI", 3.0));
    let (l, kd, kr, kphi) = (envf("R2_L", 70.0), envf("R2_KD", 4.8), envf("R2_KR", 1.6), envf("R2_KPHI", 14.4));
    let (nw, rw, vw) = (envf("R2_NW", 10.0), envf("R2_RW", 22.0), envf("R2_VW", 9.0));
    let sil = envf("R2_SIL", 0.0);
    let rp = envf("R2_RP", 4.7);
    let phase_len = envf("R2_PHASE", 14.0);
    let mut rng = Rng(match mode { Mode::Random(s) => s.wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1, _ => 1 });
    let mut pick = |slow: f64| match mode { Mode::Slow => slow, Mode::Fast => -slow, Mode::Random(_) => rng.u() * w };
    let mut cores = vec![];
    for _ in 0..5 {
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
    let mut is_write = vec![];
    for (s, r) in [(LD, vec![(O, n2), (R, n2)]), (D, vec![(R, -ni)]), (Q, vec![(O, n2)]), (O, vec![(Q, n2)]), (R, vec![(Q, -ni)])] {
        let mut v = vec![(s, n1)]; v.extend(r); loops.push(v); is_write.push(false);
    }
    let nlogic = loops.len();
    loops.push(vec![(Q, envf("R1_TAPN", n1))]); is_write.push(false);   // tap on Q (R1_TAPN 0 = tap winding absent)
    let ntap = 1;
    for c in [LD, D] { loops.push(vec![(c, nw)]); is_write.push(true); }
    let m = loops.len();
    let mut net = Net::new(cores, loops, Diode::Germanium, 1.0, mid(5), 0.0);
    for j in 0..m {
        if is_write[j] { net.diode[j] = Diode::Short; net.k[j] = 1.6; net.r[j] = rw + 0.3; net.l[j] = 5.0; }
        else {
            net.k[j] = if sil > 0.0 { sil } else { kd } * (1.0 + BOOK[4] * pick(1.0));
            if sil > 0.0 { net.diode[j] = Diode::Silicon(4.0e-6 / sil); }
            net.r[j] = if j >= nlogic { mid(5) * kr + rp } else { mid(5) * kr * (1.0 + BOOK[5] * pick(1.0)) };
            net.l[j] = if j >= nlogic { 5.0 } else { l * (1.0 + 0.15 * pick(0.0)) };
        }
    }
    let amp = n0eq * mid(3) * (1.0 + BOOK[3] * pick(-1.0));
    let rise = if mode == Mode::Fast { 1.0 } else { 2.0 };
    let ton = envf("R2_TON", phase_len - 2.0);
    // operation sequence: (ld, d)
    let mut sr = Rng(seed.wrapping_mul(0x2545_F491_4F6C_DD1D) | 1);
    let mut ops: Vec<(bool, bool)> = vec![];
    for k in 0..cycles {
        let op = if k == 0 { (true, true) } else if k == cycles * 2 / 5 { (true, false) } else if k < cycles * 2 / 5 + 1 || k < cycles * 4 / 5 { (false, sr.u() > 0.0) } else { (sr.u() > 0.55, sr.u() > 0.0) };
        ops.push(op);
    }
    let mut drive = vec![0.0; 5];
    let mut drv = Drv::new();
    let mut q = false;
    net.phi[Q] = 0.0;
    let (mut worst1, mut worst0, mut wrong) = (1.0f64, 0.0f64, 0usize);
    // initial B-slot: write op 0
    let mut write_op = |net: &mut Net, op: (bool, bool), t: f64, pulse: f64, active: bool| {
        for (idx, (&c, closed)) in [LD, D].iter().zip([op.0, op.1]).enumerate() {
            let _ = c;
            net.emf[nlogic + ntap + idx] = if active && closed { vw * pulse } else { 0.0 };
            net.r[nlogic + ntap + idx] = if active && closed { rw + 0.3 } else { 1.0e6 };
        }
        let _ = t;
    };
    let run_phase = |net: &mut Net, drv: &mut Drv, drive: &mut Vec<f64>, a_phase: bool, write: Option<(bool, bool)>, write_op: &mut dyn FnMut(&mut Net, (bool, bool), f64, f64, bool)| {
        drv.reset();
        for step in 0..(phase_len / DT) as usize {
            let t = (step as f64 + 0.5) * DT;
            let pulse = (t / rise).min(1.0).min((ton - t).max(0.0));
            let mm = drv.mmf(amp * pulse);
            for k in 0..5 { let in_a = A_STRING.contains(&k); drive[k] = if in_a == a_phase { mm } else { 0.0 }; }
            match write { Some(op) => write_op(net, op, t, pulse, true), None => write_op(net, (false, false), t, pulse, false) }
            let before = net.phi.clone();
            net.step(drive, DT);
            drv.after((0..5).filter(|k| A_STRING.contains(k) == a_phase).map(|k| before[k] - net.phi[k]).sum::<f64>());
        }
    };
    // initial: Q holds the first stored bit (0), then write op 0 in a B-slot
    run_phase(&mut net, &mut drv, &mut drive, false, Some(ops[0]), &mut write_op);
    for k in 0..cycles {
        run_phase(&mut net, &mut drv, &mut drive, true, None, &mut write_op);           // clock A
        if std::env::var("R1_DEBUG").is_ok() { println!("    after A {k}: Q {:.2} O {:.2} R {:.2} LD {:.2} D {:.2}", net.phi[Q] / net.cores[Q].flux, net.phi[O] / net.cores[O].flux, net.phi[R] / net.cores[R].flux, net.phi[LD] / net.cores[LD].flux, net.phi[D] / net.cores[D].flux); }
        let next = if k + 1 < cycles { Some(ops[k + 1]) } else { None };
        run_phase(&mut net, &mut drv, &mut drive, false, next, &mut write_op);          // clock B, write next word
        let (ld, d) = ops[k];
        q = if ld { d } else { q };
        let f = net.phi[Q] / net.cores[Q].flux;
        if std::env::var("R1_DEBUG").is_ok() { println!("    cycle {k}: op ld={} d={} want Q={} got Q {:.2} | O {:.2} R {:.2} LD {:.2} D {:.2}", ld as u8, d as u8, q as u8, f, net.phi[O] / net.cores[O].flux, net.phi[R] / net.cores[R].flux, net.phi[LD] / net.cores[LD].flux, net.phi[D] / net.cores[D].flux); }
        if q { worst1 = worst1.min(f); if f < 0.5 { wrong += 1; } } else { worst0 = worst0.max(f); if f > 0.5 { wrong += 1; } }
    }
    (worst1, worst0, wrong)
}

pub fn run() {
    let cycles = envf("R1_CYCLES", 300.0) as usize;
    let trials = envf("R2_TRIALS", 12.0) as u64;
    let w = envf("R2_W", 1.0);
    println!("rung 1 register bit: {cycles} cycles per run (load 1, hold, load 0, hold, random), N0eq {} L {} sil {}", envf("R2_N0", 30.0), envf("R2_L", 70.0), envf("R2_SIL", 0.0));
    for (nm, md) in [("slow corner", Mode::Slow), ("fast corner", Mode::Fast)] {
        let (o, z, wr) = run_seq(md, 1.0, cycles, 1);
        println!("  {nm}: worst stored ONE {o:.2}, worst ZERO {z:.2}, wrong cycles {wr}");
    }
    let (mut good, mut mo, mut mz) = (0, 1.0f64, 0.0f64);
    for s in 0..trials { let (o, z, wr) = run_seq(Mode::Random(s + 1), w, cycles, s + 7); if wr == 0 { good += 1; } mo = mo.min(o); mz = mz.max(z); }
    println!("random builds at {w}x book spreads: {good} of {trials} held and loaded correctly every cycle (worst ONE {mo:.2}, worst ZERO {mz:.2})");
}
