//! Transient of a diode-AND select matrix (RAM_LSM.md: 16 x 16, 10-turn drive windings, 4.8 cm2 Cu2O discs).
//! Every crossing: row -- [disc || disc capacitance] -- winding (R, L, back emf if it is the selected core) -- column.
//! Lines are driven by voltage sources with output resistance rd (push-pull, so every line is driven). Backward Euler.
//! Units: V, A, ohm, uH, uF, us, uWb (V*us = uWb*turn). Nodal Newton on the 16+16 line voltages; each crossing is
//! solved locally (disc capacitance and winding inductance are in the companion model).
//! Scheme A: rest rows 0 V, columns Vs (every disc reverse biased by Vs); select: selected row -> Vs, selected column -> 0.
//! Scheme B: rest everything 0 V; select: selected row -> Vs and all unselected columns -> Vs at the same edge.
//! Question: displacement current of the disc capacitance flows through the winding. Forward direction = toward switching.
//! The selected row has a current-limited driver (MX_VSEL behind MX_RSEL): a plain voltage source would run away to ~9 A after the select core saturates.
//! MX_F0 is the set-direction threshold of a select core: F0 0.21 At plus the 2.5 At DC bias winding of RAM_LSM.md.
//! Back emf of the selected core: linear in the mmf above F0, Eb at the nominal 7.3 At (2.5 At bias + 4.8 At net), at most 1.5 Eb, until its flux is used up.
//! Env: MX_MMFNOM MX_VC MX_RSEL MX_VSEL MX_R MX_C MX_N MX_AREA MX_V MX_RW MX_RD MX_L MX_EB MX_F0 MX_TR MX_TP MX_SCHEME MX_SKEW MX_DT MX_TRIALS MX_W MX_SEL MX_TRACE MX_MMFREAD
use super::cuox::NOMINAL;

fn envf(k: &str, d: f64) -> f64 { std::env::var(k).ok().and_then(|v| v.parse().ok()).unwrap_or(d) }

struct Rng(u64);
impl Rng {
    fn unit(&mut self) -> f64 {
        self.0 ^= self.0 >> 12;
        self.0 ^= self.0 << 25;
        self.0 ^= self.0 >> 27;
        let x = self.0.wrapping_mul(0x2545_F491_4F6C_DD1D) >> 11;
        x as f64 / (1u64 << 52) as f64 - 1.0
    }
}

#[derive(Clone, Copy)]
struct X { area: f64, vk: f64, rs: f64, rrev: f64, rw: f64, cd: f64 }

fn vd_of_i(x: &X, i: f64) -> f64 { x.vk * (1.0 - (-i / (0.005 * x.area)).exp()) + i * x.rs / x.area }
fn dvd_of_i(x: &X, i: f64) -> f64 { x.vk / (0.005 * x.area) * (-i / (0.005 * x.area)).exp() + x.rs / x.area }
/// disc DC current and conductance at voltage v (forward positive)
fn idc(x: &X, v: f64) -> (f64, f64) {
    if v <= 0.0 { let g = x.area / x.rrev; return (v * g, g); }
    let mut i = 0.0;
    for _ in 0..100 {
        let f = vd_of_i(x, i) - v;
        if f.abs() < 1e-11 { break; }
        i -= f / dvd_of_i(x, i);
        if i < 0.0 { i = 0.0; }
    }
    (i, 1.0 / dvd_of_i(x, i))
}

#[derive(Clone, Copy, Default)]
struct St { vdp: f64, ilp: f64 }

/// returns (iw, G = d iw / d V, vd)
fn solve_x(x: &X, st: &St, v: f64, lg: f64, cgd: f64, emf: f64, vd0: f64) -> (f64, f64, f64) {
    let rl = x.rw + lg;
    let mut vd = vd0;
    for _ in 0..60 {
        let (i, g) = idc(x, vd);
        let iw = i + cgd * (vd - st.vdp);
        let f = vd + rl * iw - lg * st.ilp + emf - v;
        let df = 1.0 + rl * (g + cgd);
        let mut d = -f / df;
        d = d.clamp(-0.5, 0.5);
        vd += d;
        if d.abs() < 1e-10 { break; }
    }
    let (i, g) = idc(x, vd);
    let iw = i + cgd * (vd - st.vdp);
    (iw, (g + cgd) / (1.0 + rl * (g + cgd)), vd)
}

fn gauss(a: &mut Vec<Vec<f64>>, b: &mut Vec<f64>) {
    let n = b.len();
    for k in 0..n {
        let mut p = k;
        for i in k + 1..n { if a[i][k].abs() > a[p][k].abs() { p = i; } }
        a.swap(k, p);
        b.swap(k, p);
        let d = a[k][k];
        for i in k + 1..n {
            let f = a[i][k] / d;
            if f != 0.0 {
                for j in k..n { a[i][j] -= f * a[k][j]; }
                b[i] -= f * b[k];
            }
        }
    }
    for k in (0..n).rev() {
        let mut s = b[k];
        for j in k + 1..n { s -= a[k][j] * b[j]; }
        b[k] = s / a[k][k];
    }
}

struct Res {
    t_read: f64, sel_peak: f64, sel_final: f64, t_flux: f64,
    fwd_peak: f64, fwd_t: f64, fwd_where: (usize, usize), rev_peak: f64,
    drv_sel: f64, drv_oth: f64, t_fwd_half: f64, ok: bool,
}

pub fn run() {
    let r = envf("MX_R", 16.0) as usize;
    let c = envf("MX_C", 16.0) as usize;
    let n = envf("MX_N", 10.0);
    let area = envf("MX_AREA", 4.8);
    let vs = envf("MX_V", 5.0);
    let vcl = envf("MX_VC", vs);
    let rw = envf("MX_RW", 0.5);
    let rd = envf("MX_RD", 0.05);
    let rsel = envf("MX_RSEL", 20.0);
    let vsel = envf("MX_VSEL", 20.0);
    let lg_h = envf("MX_L", 0.5);
    let eb = envf("MX_EB", 4.0);
    let f0 = envf("MX_F0", 2.7);
    let tr = envf("MX_TR", 2.0);
    let tp = envf("MX_TP", 12.0);
    let skew = envf("MX_SKEW", 0.0);
    let dt = envf("MX_DT", 0.02);
    let trials = envf("MX_TRIALS", 1.0) as usize;
    let w = envf("MX_W", 1.0);
    let mmfread = envf("MX_MMFREAD", 6.75);
    let mmfnom = envf("MX_MMFNOM", 7.3);
    let scheme = std::env::var("MX_SCHEME").unwrap_or("A".into());
    let sel_s = std::env::var("MX_SEL").unwrap_or("5,9".into());
    let trace = std::env::var("MX_TRACE").is_ok();
    let mut it = sel_s.split(',').map(|s| s.parse::<usize>().unwrap());
    let (sr, sc) = (it.next().unwrap(), it.next().unwrap());
    println!("seltrans {r}x{c}, {n} turns, disc {area} cm2 ({:.3} uF), unselected columns {vcl} V, winding {rw} ohm + {lg_h} uH, driver {rd} ohm (selected row: {vsel} V behind {rsel} ohm), back emf {eb} V, edge {tr} us, pulse {tp} us, scheme {scheme}, skew +-{skew} us, spread x{w}, {trials} trials, select ({sr},{sc})",
        area * NOMINAL.cap);
    let mut rng = Rng(0xDEAD_BEEF_1234_5678);
    let mut worst: Option<Res> = None;
    for t in 0..trials.max(1) {
        let mut xs = vec![vec![X { area, vk: NOMINAL.vk, rs: NOMINAL.rs, rrev: NOMINAL.rrev, rw, cd: area * NOMINAL.cap }; c]; r];
        if t > 0 {
            for i in 0..r {
                for j in 0..c {
                    let a = area * (1.0 + w * 0.2 * rng.unit());
                    let x = &mut xs[i][j];
                    x.area = a;
                    x.cd = a * NOMINAL.cap * (1.0 + w * 0.2 * rng.unit());
                    x.vk = NOMINAL.vk * (1.0 + w * 0.1 * rng.unit());
                    x.rs = NOMINAL.rs * (1.0 + w * 0.3 * rng.unit());
                    x.rrev = NOMINAL.rrev * (1.0 + w * 0.5 * rng.unit());
                    x.rw = rw * (1.0 + w * 0.2 * rng.unit());
                }
            }
        }
        // per-line edge times
        let ton_r: Vec<f64> = (0..r).map(|_| skew * rng.unit()).collect();
        let ton_c: Vec<f64> = (0..c).map(|_| skew * rng.unit()).collect();
        let toff_r: Vec<f64> = (0..r).map(|_| tp + skew * rng.unit()).collect();
        let toff_c: Vec<f64> = (0..c).map(|_| tp + skew * rng.unit()).collect();
        let (rest_r, act_r): (Vec<f64>, Vec<f64>) = (0..r).map(|i| (0.0, if i == sr { vsel } else { 0.0 })).unzip();
        let (rest_c, act_c): (Vec<f64>, Vec<f64>) = (0..c).map(|j| {
            if scheme == "A" { (vcl, if j == sc { 0.0 } else { vcl }) } else { (0.0, if j == sc { 0.0 } else { vcl }) }
        }).unzip();
        let ramp = |t: f64, ton: f64, toff: f64| ((t - ton) / tr).clamp(0.0, 1.0) - ((t - toff) / tr).clamp(0.0, 1.0);
        let t_start = -20.0;
        let t_end = tp + 3.0 * tr + 20.0;
        let nsteps = ((t_end - t_start) / dt) as usize;
        let mut st = vec![vec![St::default(); c]; r];
        let mut vdl = vec![vec![0.0f64; c]; r];
        let mut vr = rest_r.clone();
        let mut vc = rest_c.clone();
        for i in 0..r { for j in 0..c { st[i][j].vdp = vr[i] - vc[j]; vdl[i][j] = vr[i] - vc[j]; } }
        let mut iwp = vec![vec![0.0f64; c]; r];
        let mut flux = 1.0f64;
        let lg = lg_h / dt;
        let cgd_of = |x: &X| x.cd / dt;
        let mut res = Res { t_read: f64::NAN, sel_peak: 0.0, sel_final: 0.0, t_flux: f64::NAN, fwd_peak: 0.0, fwd_t: 0.0, fwd_where: (0, 0), rev_peak: 0.0, drv_sel: 0.0, drv_oth: 0.0, t_fwd_half: f64::NAN, ok: true };
        let mut next_trace = 0.0;
        let mut dump: Vec<(f64, f64)> = Vec::new();
        for s in 0..nsteps {
            let tm = t_start + (s + 1) as f64 * dt;
            let src_r: Vec<f64> = (0..r).map(|i| rest_r[i] + (act_r[i] - rest_r[i]) * ramp(tm, ton_r[i], toff_r[i])).collect();
            let src_c: Vec<f64> = (0..c).map(|j| rest_c[j] + (act_c[j] - rest_c[j]) * ramp(tm, ton_c[j], toff_c[j])).collect();
            let emf_of = |iw: f64, fl: f64| if fl > 0.0 { eb * ((n * iw - f0) / (mmfnom - f0)).clamp(0.0, 1.5) } else { 0.0 };
            let mut cur = vec![vec![0.0f64; c]; r];
            let mut gg = vec![vec![0.0f64; c]; r];
            let mut conv = false;
            for _outer in 0..120 {
                for i in 0..r { for j in 0..c {
                    let emf = if i == sr && j == sc { emf_of(st[i][j].ilp, flux) } else { 0.0 };
                    let (iw, g, vd) = solve_x(&xs[i][j], &st[i][j], vr[i] - vc[j], lg, cgd_of(&xs[i][j]), emf, vdl[i][j]);
                    cur[i][j] = iw; gg[i][j] = g; vdl[i][j] = vd; iwp[i][j] = iw;
                }}
                let nn = r + c;
                let mut a = vec![vec![0.0f64; nn]; nn];
                let mut b = vec![0.0f64; nn];
                for i in 0..r {
                    let mut sumi = 0.0; let mut sumg = 0.0;
                    for j in 0..c {
                        sumi += cur[i][j]; sumg += gg[i][j];
                        a[i][r + j] = -gg[i][j];
                    }
                    let rdi = if i == sr { rsel } else { rd };
                    a[i][i] = sumg + 1.0 / rdi;
                    b[i] = -(sumi + (vr[i] - src_r[i]) / rdi);
                }
                for j in 0..c {
                    let mut sumi = 0.0; let mut sumg = 0.0;
                    for i in 0..r {
                        sumi += cur[i][j]; sumg += gg[i][j];
                        a[r + j][i] = -gg[i][j];
                    }
                    a[r + j][r + j] = sumg + 1.0 / rd;
                    b[r + j] = -(-sumi + (vc[j] - src_c[j]) / rd);
                }
                gauss(&mut a, &mut b);
                let mx = b.iter().fold(0.0f64, |m, d| m.max(d.abs()));
                let sc_ = if mx > 1.0 { 1.0 / mx } else { 1.0 };
                for i in 0..r { vr[i] += sc_ * b[i]; }
                for j in 0..c { vc[j] += sc_ * b[r + j]; }
                if mx * sc_ < 1e-7 && sc_ == 1.0 { conv = true; break; }
            }
            if !conv { res.ok = false; }
            // final evaluation at the converged line voltages, commit state
            for i in 0..r { for j in 0..c {
                let emf = if i == sr && j == sc { emf_of(st[i][j].ilp, flux) } else { 0.0 };
                let (iw, _g, vd) = solve_x(&xs[i][j], &st[i][j], vr[i] - vc[j], lg, cgd_of(&xs[i][j]), emf, vdl[i][j]);
                cur[i][j] = iw; vdl[i][j] = vd; iwp[i][j] = iw;
                if i == sr && j == sc { flux -= emf * dt / n; }
                st[i][j] = St { vdp: vd, ilp: iw };
            }}
            if tm < 0.0 { continue; }
            let msel = n * cur[sr][sc];
            if t == 0 && s % 5 == 0 { dump.push((tm, msel)); }
            if tm < tp {
                if res.t_read.is_nan() && msel >= mmfread { res.t_read = tm; }
                res.sel_peak = res.sel_peak.max(msel);
                res.sel_final = msel;
            }
            if res.t_flux.is_nan() && flux <= 0.0 { res.t_flux = tm; }
            for i in 0..r { for j in 0..c {
                if i == sr && j == sc { continue; }
                let m = n * cur[i][j];
                if m > res.fwd_peak { res.fwd_peak = m; res.fwd_t = tm; res.fwd_where = (i, j); }
                if res.t_fwd_half.is_nan() && m > 0.5 * f0 { res.t_fwd_half = tm; }
                if -m > res.rev_peak { res.rev_peak = -m; }
            }}
            let dr = |i: usize| -> f64 { ((src_r[i] - vr[i]) / if i == sr { rsel } else { rd }).abs() };
            let dc_ = |j: usize| -> f64 { ((vc[j] - src_c[j]) / rd).abs() };
            for i in 0..r { if i == sr { res.drv_sel = res.drv_sel.max(dr(i)); } else { res.drv_oth = res.drv_oth.max(dr(i)); } }
            for j in 0..c { if j == sc { res.drv_sel = res.drv_sel.max(dc_(j)); } else { res.drv_oth = res.drv_oth.max(dc_(j)); } }
            if trace && tm >= next_trace {
                next_trace += 1.0;
                let mut wu = 0.0f64;
                for i in 0..r { for j in 0..c { if !(i == sr && j == sc) { wu = wu.max(n * cur[i][j]); } } }
                println!("  t {tm:6.2}  sel {:7.3} At  worst unselected fwd {wu:7.4} At  flux left {flux:5.3}  row {:5.2} V col {:5.2} V", msel, vr[sr], vc[sc]);
            }
        }
        if t == 0 {
            if let Ok(path) = std::env::var("MX_DUMP") {
                let txt: String = dump.iter().map(|(a, b)| format!("{a:.3} {b:.4}\n")).collect();
                std::fs::write(path, txt).unwrap();
            }
        }
        if t == 0 || worst.as_ref().map_or(true, |w0| res.fwd_peak > w0.fwd_peak) {
            if t == 0 {
                println!("nominal: selected mmf reaches {mmfread} At at {:.2} us, peak {:.2} At, final {:.2} At, core flux done at {:.2} us; unselected forward peak {:.4} At = {:.0} % of F0 ({f0} At) at {:.2} us in ({},{}), first above half F0 at {:.2} us; reverse peak {:.3} At; peak driver current selected {:.2} A, unselected {:.2} A{}",
                    res.t_read, res.sel_peak, res.sel_final, res.t_flux, res.fwd_peak, 100.0 * res.fwd_peak / f0, res.fwd_t, res.fwd_where.0, res.fwd_where.1, res.t_fwd_half, res.rev_peak, res.drv_sel, res.drv_oth,
                    if res.ok { "" } else { "  (NOT CONVERGED)" });
            }
            worst = Some(res);
        }
    }
    if trials > 1 {
        let w0 = worst.unwrap();
        println!("worst of {trials}: unselected forward peak {:.4} At = {:.0} % of F0, selected reaches {mmfread} At at {:.2} us, driver peak sel {:.2} A / other {:.2} A", w0.fwd_peak, 100.0 * w0.fwd_peak / f0, w0.t_read, w0.drv_sel, w0.drv_oth);
    }
}
