//! `sdloop contact`: a contact-driven (DC) input and `sdloop relay`: a clocked core driving a relay coil (TAPE_MACHINE.md).
//! contact: core IN is set by a DC current from a battery through a contact (CT_V volts, CT_R ohm, CT_NW turns, bounce), read by clock A;
//!   its output loop sets the follower F (read by clock B). Right: F is ONE after clock A in every cycle where the contact was closed and stable.
//! relay: core P set by a switch-written winding in clock A, read by clock B; its output loop (RL_N turns) carries the relay coil (RL_R ohm, RL_L henry).
//! Env as rung1/rung2 (R2_*), plus CT_*, RL_*, CT_CYCLES, CT_TRIALS.
use super::cuox::Diode;
use super::net::{Core, Net};
use super::rung2::{envf, Drv, Rng};
use super::{mid, BOOK};
const DT: f64 = 0.05;
#[derive(Clone, Copy, PartialEq)]
enum Mode { Slow, Fast, Random(u64) }
fn make_cores(mode: Mode, n: usize, pick: &mut dyn FnMut(f64) -> f64) -> Vec<Core> {
    let kphi = envf("R2_KPHI", 14.4);
    (0..n).map(|_| {
        let flux = mid(0) * kphi * (1.0 + BOOK[0] * match mode { Mode::Random(_) => pick(0.0), _ => 0.0 });
        let threshold = match mode {
            Mode::Slow => mid(1) * (1.0 + BOOK[1]),
            Mode::Fast => 0.15 * mid(1) / 0.21,
            Mode::Random(_) => (0.185 + 0.035 * pick(0.0)) * mid(1) / 0.21,
        };
        let gs = mid(2) * (1.0 + BOOK[2] * pick(1.0));
        Core { flux, threshold, gs, squareness: 0.9 }
    }).collect()
}
/// contact test. Returns (worst ONE of F over stable-closed cycles, worst ZERO over stable-open cycles, wrong stable cycles, stable cycles counted)
fn run_contact(mode: Mode, cycles: usize, seed: u64, ct_r_extra: f64) -> (f64, f64, usize, usize) {
    let (n0eq, n1, n2) = (envf("R2_N0", 45.0), envf("R2_N1", 12.0), envf("R2_N2", 2.0));
    let (l, kd, kr) = (envf("R2_L", 70.0), envf("R2_KD", 4.8), envf("R2_KR", 1.6));
    let sil = envf("R2_SIL", 5.0); let phase_len = envf("R2_PHASE", 14.0);
    let (ctv, ctr, ctn) = (envf("CT_V", 4.0), envf("CT_R", 20.0), envf("CT_NW", 8.0));
    let mut rng = Rng(match mode { Mode::Random(s) => s.wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1, _ => 1 });
    let mut pick = |slow: f64| match mode { Mode::Slow => slow, Mode::Fast => -slow, Mode::Random(_) => rng.u() * envf("R2_W", 1.0) };
    let cores = make_cores(mode, 2, &mut pick);          // 0 = IN, 1 = F
    let loops = vec![vec![(0usize, n1), (1usize, n2)], vec![(0usize, ctn)]];
    let mut net = Net::new(cores, loops, Diode::Germanium, 1.0, mid(5), 0.0);
    net.k[0] = sil * (1.0 + BOOK[4] * pick(1.0)); net.diode[0] = Diode::Silicon(4.0e-6 / sil);
    net.r[0] = mid(5) * kr * (1.0 + BOOK[5] * pick(1.0)); net.l[0] = l * (1.0 + 0.15 * pick(0.0));
    if std::env::var("CT_NODIODE").is_ok() { net.diode[1] = Diode::Short; net.k[1] = 1.6; } else { net.diode[1] = Diode::Silicon(4.0e-6); net.k[1] = 1.0; } net.l[1] = 5.0;
    let amp = n0eq * mid(3) * (1.0 + BOOK[3] * pick(-1.0));
    let rise = 2.0; let ton = phase_len - 2.0;
    // contact schedule per cycle: stable runs of 6..14 cycles, then a transition with chatter for CT_BOUNCE cycles (state random each cycle)
    let mut sr = Rng(seed.wrapping_mul(0x2545_F491_4F6C_DD1D) | 1);
    let bounce = envf("CT_BOUNCE", 3.0) as usize;
    let mut state = vec![false; cycles + 2]; let mut stable = vec![false; cycles + 2];
    let (mut cur, mut k) = (false, 0usize);
    while k < cycles + 2 {
        let run = 6 + ((sr.u() + 1.0) * 4.0) as usize;
        for j in 0..run { if k + j < cycles + 2 { state[k + j] = cur; stable[k + j] = true; } }
        k += run; cur = !cur;
        for _ in 0..bounce { if k < cycles + 2 { state[k] = sr.u() > 0.0; stable[k] = false; k += 1; } }
    }
    let mut drv = Drv::new();
    let (mut w1, mut w0, mut wrong, mut n) = (1.0f64, 0.0f64, 0usize, 0usize);
    let mut drive = vec![0.0; 2];
    for k in 0..cycles {
        for a_phase in [true, false] {
            drv.reset();
            for step in 0..(phase_len / DT) as usize {
                let t = (step as f64 + 0.5) * DT; let pulse = (t / rise).min(1.0).min((ton - t).max(0.0));
                let mm = drv.mmf(amp * pulse);
                drive[0] = if a_phase { mm } else { 0.0 }; drive[1] = if a_phase { 0.0 } else { mm };
                let closed = state[k];
                net.emf[1] = if closed { ctv } else { 0.0 }; net.r[1] = if closed { ctr + ct_r_extra + 0.3 } else { 1.0e6 };
                let before = net.phi.clone();
                net.step(&drive, DT);
                let idx: Vec<usize> = (0..2).filter(|&c| (c == 0) == a_phase).collect();
                drv.after(idx.iter().map(|&c| before[c] - net.phi[c]).sum::<f64>());
            }
            if a_phase && k >= 2 && stable[k] && stable[k - 1] {
                let f = net.phi[1] / net.cores[1].flux; n += 1;
                if state[k] { w1 = w1.min(f); if f < 0.5 { wrong += 1; } } else { w0 = w0.max(f); if f > 0.5 { wrong += 1; } }
            }
        }
    }
    (w1, w0, wrong, n)
}
/// relay test: the core P (set in clock A, read in clock B) drives a relay coil (RL_R ohm, RL_L henry) through a series diode drop RL_VD1 (one 1N4148: 0.7 V;
/// the 5-diode logic stack is 3.5 V); a freewheel diode across the coil (drop RL_VD2) carries the coil current between pulses. The core is simulated with a
/// 10 kohm output loop (current negligible), its output emf n dphi/dt is the source of the coil ODE. Not included: the coil current's mmf on the core (n*I, see doc).
/// Returns (mean coil mA with ONE, mean mA with ZERO, ripple p-p mA with ONE), sampled once per cycle.
fn run_relay(mode: Mode, cycles: usize) -> (f64, f64, f64) {
    let (n0eq, n1) = (envf("R2_N0", 45.0), envf("RL_N", 12.0));
    let phase_len = envf("R2_PHASE", 14.0);
    let (rr, rl) = (envf("RL_R", 40.0), envf("RL_L", 0.5) * 1.0e6);
    let (vd1, vd2) = (envf("RL_VD1", 0.7), envf("RL_VD2", 0.7));
    let (nw, rw, vw) = (envf("R2_NW", 10.0), envf("R2_RW", 22.0), envf("R2_VW", 9.0));
    let mut rng = Rng(match mode { Mode::Random(s) => s.wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1, _ => 1 });
    let mut pick = |slow: f64| match mode { Mode::Slow => slow, Mode::Fast => -slow, Mode::Random(_) => rng.u() * envf("R2_W", 1.0) };
    let cores = make_cores(mode, 1, &mut pick);
    let loops = vec![vec![(0usize, n1)], vec![(0usize, nw)]];
    let mut net = Net::new(cores, loops, Diode::Germanium, 1.0, 1.0e4, 0.0);
    net.diode[0] = Diode::Short; net.k[0] = 1.0; net.r[0] = 1.0e4; net.l[0] = 0.0;
    net.diode[1] = Diode::Short; net.k[1] = 1.6; net.l[1] = 5.0;
    let amp = n0eq * mid(3); let rise = 2.0; let ton = phase_len - 2.0;
    let mut drv = Drv::new(); let mut drive = vec![0.0; 1];
    let mut il = 0.0f64;                      // coil current, A
    let (mut s1, mut c1, mut s0, mut c0, mut lo, mut hi) = (0.0f64, 0.0f64, 0.0f64, 0.0f64, 1e9f64, -1e9f64);
    for k in 0..cycles {
        let on = k < cycles / 2;
        for a_phase in [true, false] {
            drv.reset();
            for step in 0..(phase_len / DT) as usize {
                let t = (step as f64 + 0.5) * DT; let pulse = (t / rise).min(1.0).min((ton - t).max(0.0));
                let mm = drv.mmf(amp * pulse);
                drive[0] = if a_phase { 0.0 } else { mm };
                net.emf[1] = if a_phase && on { vw * pulse } else { 0.0 }; net.r[1] = if a_phase && on { rw + 0.3 } else { 1.0e6 };
                let before = net.phi[0];
                net.step(&drive, DT);
                let dphi = net.phi[0] - before;
                if !a_phase { drv.after(-dphi); }
                // emf of the output winding when the core is being reset (flux falls): n * |dphi|/dt
                let e = if !a_phase { -n1 * dphi / DT } else { 0.0 };
                let vc = if e - vd1 > rr * il { e - vd1 } else if il > 0.0 { -vd2 } else { 0.0 };
                il = (il + DT * (vc - rr * il) / rl).max(0.0);
            }
            if a_phase && k > 0 {
                let i = il * 1000.0;
                if on && k > cycles * 3 / 8 { s1 += i; c1 += 1.0; lo = lo.min(i); hi = hi.max(i); }
                if !on && k > cycles / 2 + cycles / 4 { s0 += i; c0 += 1.0; }
            }
        }
    }
    (s1 / c1.max(1.0), s0 / c0.max(1.0), hi - lo)
}
pub fn run_contact_main() {
    let cycles = envf("CT_CYCLES", 150.0) as usize; let trials = envf("CT_TRIALS", 10.0) as u64;
    println!("contact input: {} V, {} ohm + {} extra, {} turns, bounce {} cycles, N0eq {}, {} cycles", envf("CT_V", 4.0), envf("CT_R", 20.0), envf("CT_RX", 0.0), envf("CT_NW", 8.0), envf("CT_BOUNCE", 3.0), envf("R2_N0", 45.0), cycles);
    for (nm, md) in [("slow corner", Mode::Slow), ("fast corner", Mode::Fast)] {
        let (o, z, w, n) = run_contact(md, cycles, 1, envf("CT_RX", 0.0));
        println!("  {nm}: worst ONE {o:.2}, worst ZERO {z:.2}, wrong {w} of {n} stable cycles");
    }
    let (mut good, mut mo, mut mz) = (0, 1.0f64, 0.0f64);
    for s in 0..trials { let (o, z, w, _) = run_contact(Mode::Random(s + 1), cycles, s + 7, envf("CT_RX", 0.0)); if w == 0 { good += 1; } mo = mo.min(o); mz = mz.max(z); }
    println!("  random builds at {}x book spreads: {good} of {trials} correct (worst ONE {mo:.2}, worst ZERO {mz:.2})", envf("R2_W", 1.0));
}
pub fn run_relay_main() {
    let cycles = envf("CT_CYCLES", 400.0) as usize; let trials = envf("CT_TRIALS", 6.0) as u64;
    println!("relay drive: coil {} ohm {} H, {} turns on the core, N0eq {}, {} cycles", envf("RL_R", 40.0), envf("RL_L", 0.5), envf("RL_N", 12.0), envf("R2_N0", 45.0), cycles);
    for (nm, md) in [("slow corner", Mode::Slow), ("fast corner", Mode::Fast)] {
        let (a, b, r) = run_relay(md, cycles);
        println!("  {nm}: coil current ONE {a:.1} mA (ripple {r:.1} mA p-p), ZERO {b:.2} mA");
    }
    let (mut lo, mut hi, mut z) = (1e9f64, 0.0f64, 0.0f64);
    for s in 0..trials { let (a, b, _) = run_relay(Mode::Random(s + 1), cycles); lo = lo.min(a); hi = hi.max(a); z = z.max(b); }
    println!("  random builds: ONE {lo:.1} to {hi:.1} mA, worst ZERO {z:.2} mA");
}
