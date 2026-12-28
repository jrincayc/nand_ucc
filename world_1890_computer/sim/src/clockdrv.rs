//! `sdloop clockdrv`: one clock channel as a circuit: rail -> core string (NT turns each, NC cores flipping, 3 uH wiring) -> power MOSFET (square-law with
//! Coss, Cgs, Cgd) -> source resistor Rs -> ground; error-amp integrator drives the gate; flyback diode drain->rail. Units: us, uH, V, A, uF, ohm.
//! Env: CD_V rail, CD_I commanded amps, CD_NT, CD_NC, CD_KF threshold scale (x0.21 At), CD_RS, CD_KC (integrator gain, 1/us), CD_RG, CD_LS, CD_RW,
//! CD_TON (end of flat top, us), CD_PHASE, CD_FW (1 = flyback diode present), CD_K MOSFET K (A/V^2), CD_FLIP (1 = cores flip, 0 = already saturated).
use super::mid;

fn envf(k: &str, d: f64) -> f64 { std::env::var(k).ok().and_then(|v| v.parse().ok()).unwrap_or(d) }

pub fn run() {
    let v_rail = envf("CD_V", 100.0);
    let i_cmd = envf("CD_I", 0.68);
    let nt = envf("CD_NT", 10.0);
    let nc = envf("CD_NC", 7.0);
    let kf = envf("CD_KF", 1.0);
    let rs = envf("CD_RS", 0.5);
    let kc = envf("CD_KC", 10.0);
    let rg = envf("CD_RG", 10.0);
    let ls = envf("CD_LS", 3.0);
    let rser = envf("CD_RSER", 0.0);   // > 0: no regulator, gate switched hard on, series resistor limits the current
    let rw = envf("CD_RW", 0.5) + rser;
    let phase = envf("CD_PHASE", 14.0);
    let ton = envf("CD_TON", phase - 3.0);
    let fw = envf("CD_FW", 1.0) > 0.5;
    let kfet = envf("CD_K", 2.0);
    let flip = envf("CD_FLIP", 1.0) > 0.5;
    let (vth, cgs, cgd, coss) = (3.5, 1.17e-3, 1.3e-4, 5.0e-4);   // IRF640-like: Ciss 1300 pF, Crss 130 pF, Coss + stray 500 pF
    let rise = 2.0;
    let dt = 0.0002;
    let phis = mid(0) * 14.4;           // uWb per core
    let f0 = mid(1) * kf;               // At
    let gs = mid(2);                    // At us
    let mut phi = vec![if flip { phis } else { 0.0 }; nc as usize];   // flux still to flip (uWb)
    let (mut i, mut vds, mut vgate, mut vgs) = (0.0f64, v_rail, 0.0f64, 0.0f64);
    let mut e_ser = 0.0f64;
    let (mut e_fet, mut e_rs, mut i_pk, mut vds_pk, mut vds_pk_off) = (0.0, 0.0, 0.0f64, 0.0f64, 0.0f64);
    let (mut t90, mut t_flip) = (-1.0f64, -1.0f64);
    let (mut i_after_peak, mut vg_pk) = (0.0f64, 0.0f64);
    let steps = ((phase + 6.0) / dt) as usize;
    let mut vds_prev = vds;
    for s in 0..steps {
        let t = (s as f64 + 0.5) * dt;
        let cmd = (t / rise).min(1.0).min((ton + 1.0 - t).max(0.0)) * i_cmd;
        let vs = i * rs;
        // error amplifier (integrator, output 0..12 V, slew 20 V/us)
        let dvg = (kc * (cmd * rs - vs)).clamp(-20.0, 20.0);
        let aw = envf("CD_AW", 1.5);
        let vg_lim = if aw > 0.0 { vth + (2.0 * aw * i_cmd / kfet).sqrt() + aw * i_cmd * rs } else { 12.0 };
        vgate = (vgate + dvg * dt).clamp(0.0, vg_lim.min(12.0));
        if rser > 0.0 { vgate = if t < ton + 1.0 { 10.0 } else { 0.0 }; }
        vg_pk = vg_pk.max(vgate);
        // gate network with Miller feedback
        let dvds = (vds - vds_prev) / dt; vds_prev = vds;
        let vgn = vgate - vs;
        vgs += dt * (((vgn - vgs) / rg) + cgd * dvds) / (cgs + cgd);
        // MOSFET drain current (square law, smooth saturation)
        let vov = (vgs - vth).max(0.0);
        let isat = 0.5 * kfet * vov * vov;
        let id = if vov > 0.0 { isat * (2.0 * vds.max(0.0) / vov.max(1e-9)).tanh() } else { 0.0 };
        // core string: emf from flux flip
        let f = nt * i;
        let mut emf = 0.0;
        for p in phi.iter_mut() {
            if *p > 0.0 && f > f0 {
                let rate = (phis * (f - f0) / gs).min(*p / dt);
                *p -= rate * dt;
                emf += nt * rate;
            }
        }
        let rem: f64 = phi.iter().sum();
        if flip && t_flip < 0.0 && rem < 0.02 * phis * nc { t_flip = t; }
        // flyback diode drain -> rail (anode at drain), 2 ohm series
        let idf = if fw && vds > v_rail + 0.7 { (vds - v_rail - 0.7) / 2.0 } else { 0.0 };
        // string inductor and drain capacitance
        let di = (v_rail - emf - i * (rw + rs) - vds) / ls;
        i = (i + di * dt).max(-0.0);
        vds += dt * (i - id - idf) / coss;
        vds = vds.max(-0.7);
        let p_fet = vds * id;
        if std::env::var("CD_TRACE").is_ok() && s % 5000 == 0 { println!("t {t:.2} i {i:.3} cmd {cmd:.3} vds {vds:.1} vgs {vgs:.2} vg {vgate:.2} id {id:.3} emf {emf:.1}"); }
        if t < phase + 4.0 { e_fet += p_fet * dt; e_rs += i * i * rs * dt; e_ser += i * i * rser * dt; }
        i_pk = i_pk.max(i);
        if t > t_flip + 0.5 && t_flip > 0.0 && t < ton { i_after_peak = i_after_peak.max(i); }
        if t < ton { vds_pk = vds_pk.max(vds); } else { vds_pk_off = vds_pk_off.max(vds); }
        if t90 < 0.0 && i > 0.9 * i_cmd { t90 = t; }
    }
    println!("CD: rail {v_rail} V, cmd {i_cmd} A, NT {nt}, NC {nc}, KF {kf}, Rs {rs}, Kc {kc}, Rg {rg}, Ls {ls} uH, flyback {}, cores {}", if fw { "yes" } else { "no" }, if flip { "flip" } else { "saturated" });
    println!("  time to 90% of command {} us, cores flipped by {} us, peak current {:.3} A (overshoot {:.0} % of cmd), peak after flip {:.3} A", if t90 < 0.0 { "never".to_string() } else { format!("{t90:.2}") }, if t_flip < 0.0 { "n/a".to_string() } else { format!("{t_flip:.2}") }, i_pk, 100.0 * (i_pk / i_cmd - 1.0), i_after_peak);
    println!("  Vds peak during pulse {vds_pk:.0} V, after turn-off {vds_pk_off:.0} V, gate peak {vg_pk:.1} V");
    println!("  MOSFET energy per pulse {:.0} uJ, Rs {:.0} uJ, series resistor {:.0} uJ (= {:.2} W at 5 kHz, {:.1} W at 35 kHz); average MOSFET power: {:.2} W at 1 kHz, {:.2} W at 5 kHz, {:.2} W at 20 kHz, {:.1} W at 35 kHz (both strings alternate: per channel the pulse rate is half the clock rate)", e_fet, e_rs, e_ser, e_ser * 5e-3, e_ser * 35e-3, e_fet * 1e-6 * 1e3, e_fet * 1e-6 * 5e3, e_fet * 1e-6 * 20e3, e_fet * 1e-6 * 35e3);
}
