//! `sdloop sinedrv`: one clock string driven from a sine source (alternator) through a series choke and a rectifier disc (CLOCK.md, energy-recovering drive).
//! Source Vs = V sin(2 pi t / T), choke Ls, optional series capacitor C (0 = none), rectifier (Vf + Rd), string of NC cores of NT turns in series, wire Rw ohm per core,
//! wiring inductance Lw. The cores are viscous (same MID parameters as clockdrv.rs; use DEMO_KPHI=0.0694 for the book core). Cores are reset before every cycle
//! (by the other phase in the machine). The positive half-cycle drives this string; the other string of the pair uses the negative half-cycle.
//! Loaded flip model: rate = Phi/SD_TFLIP x (F - F0)/(SD_FNOM - F0), capped at 1.5 x; SD_TFLIP 8 us, SD_FNOM 5.1 At. Env: SD_V amplitude (V), SD_LS (uH), SD_C (uF), SD_NC, SD_NT, SD_RW, SD_VF, SD_RD, SD_T (us), SD_FAST (1 = report a compact line for scans).
//! Result: all cores flipped?, time to flip, peak current, energies per cycle: source real, cores, wire, rectifier, choke residual; efficiency core/(source real).
use super::mid;
fn envf(k: &str, d: f64) -> f64 { std::env::var(k).ok().and_then(|v| v.parse().ok()).unwrap_or(d) }
pub fn run() {
    let (v, ls, c) = (envf("SD_V", 60.0), envf("SD_LS", 2000.0), envf("SD_C", 0.0));
    let (nc, nt, rw, vf, rd, per) = (envf("SD_NC", 56.0), envf("SD_NT", 29.0), envf("SD_RW", 0.15), envf("SD_VF", 0.5), envf("SD_RD", 2.0), envf("SD_T", 56.0));
    let lw = envf("SD_LW", 5.0);
    // loaded flip: a core in a working loop flips at phis / tflip when the drive is the nominal fnom (5.1 At = 45 units), linear in (F - f0) (the loop, not the core, limits the speed)
    let (tflip, fnom) = (envf("SD_TFLIP", 8.0), envf("SD_FNOM", 5.1));
    let (phis, f0, gs) = (mid(0) * 14.4, mid(1), mid(2));
    let dt = 0.005; let ncores = nc as usize;
    let w = 2.0 * std::f64::consts::PI / per;
    let (mut i, mut vc) = (0.0f64, 0.0f64);
    let mut last = (0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, f64::NAN, 0.0, 0.0f64); // e_src, e_core, e_wire, e_diode, i_pk, flipped, apparent, t_done, i_rms2, vpk
    for cyc in 0..4 {
        let mut phi = vec![phis; ncores];
        let (mut es, mut ec, mut ew, mut ed, mut ipk, mut t_done, mut irms, mut vpk) = (0.0, 0.0, 0.0, 0.0, 0.0f64, f64::NAN, 0.0, 0.0f64);
        let steps = (per / dt) as usize;
        for s in 0..steps {
            let t = (s as f64 + 0.5) * dt;
            let vs = v * (w * t).sin();
            let f = nt * i;
            let mut emf = 0.0;
            for p in phi.iter_mut() {
                if *p > 0.0 && f > f0 {
                    let rate = (phis / tflip * ((f - f0) / (fnom - f0)).min(1.5)).min(*p / dt);
                    *p -= rate * dt;
                    emf += nt * rate;
                }
            }
            let rtot = rw * nc + rd;
            let vdrive = vs - vc - vf - emf - i * rtot;
            let can = i > 0.0 || vdrive > 0.0;
            if can {
                let di = vdrive / (ls + lw);
                let ni = (i + di * dt).max(0.0);
                let ibar = 0.5 * (i + ni);
                es += vs * ibar * dt; ec += emf * ibar * dt; ew += ibar * ibar * rw * nc * dt; ed += (vf * ibar + ibar * ibar * rd) * dt;
                irms += ibar * ibar * dt;
                vc += if c > 0.0 { ibar * dt / c } else { 0.0 };
                i = ni;
                vpk = vpk.max(vs - vc).max(emf + i * rtot);
            }
            ipk = ipk.max(i);
            if t_done.is_nan() && phi.iter().sum::<f64>() < 0.01 * phis * nc { t_done = t; }
        }
        let left = phi.iter().filter(|&&p| p > 0.02 * phis).count();
        last = (es, ec, ew, ed, ipk, (ncores - left) as f64, irms, t_done, i, vpk);
        let _ = cyc;
    }
    let (es, ec, ew, ed, ipk, fl, _, td, ires, vpk) = last;
    let e_ideal = nc * nt * phis * (f0 / nt + 0.0); // placeholder unused
    let _ = e_ideal;
    let cores_e = ec;
    let eff = if es > 0.0 { cores_e / es } else { 0.0 };
    println!("SD: V {v} Ls {ls} uH C {c} uF NC {nc} NT {nt} Rw {rw} Vf {vf} T {per}: flipped {fl:.0}/{nc}, time to flip {td:.1} us, peak I {ipk:.3} A, residual I {ires:.3} A, Vpk {vpk:.0} V");
    println!("  per cycle: source real {:.1} uJ, cores {:.1} uJ ({:.2} uJ each), wire {:.1} uJ, rectifier {:.1} uJ; efficiency cores/source {:.2}; source real power per string {:.2} W", es, ec, ec / nc, ew, ed, eff, es / per);
}
