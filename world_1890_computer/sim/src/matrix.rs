//! DC model of a diode-AND select matrix (ROM.md R5, RAM_LSM.md): R rows x C columns, a Cu2O disc in series with a core's
//! drive winding at every crossing, forward when the row is above the column. Steady state of the flat top of the select pulse.
//! Nodes: R row lines and C column lines, each tied to a driver (voltage source with output resistance rd) or left open.
//! Crossing current from v = Vd(i) + i*rw (+ emf in the selected crossing), reverse: ohmic rrev/area.
//! Not modelled: line resistance between crossings (lumped in rd), transients (see `chain rope` with SEL_AREA), capacitance.
//! Env: MX_R MX_C MX_N(turns) MX_AREA MX_V MX_RW MX_RD MX_EMF MX_MODE(driven|floating) MX_TRIALS MX_W MX_RREV(scale) MX_THR(At)
use super::cuox::NOMINAL;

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
struct Br {
    area: f64,
    vk: f64,
    rs: f64,
    rrev: f64,
    rw: f64,
    emf: f64,
}

fn vd(b: &Br, i: f64) -> f64 {
    b.vk * (1.0 - (-i / (0.005 * b.area)).exp()) + i * b.rs / b.area
}
fn dvd(b: &Br, i: f64) -> f64 {
    b.vk / (0.005 * b.area) * (-i / (0.005 * b.area)).exp() + b.rs / b.area
}
/// current and conductance of the branch for v across it
fn branch(b: &Br, v: f64) -> (f64, f64) {
    let v = v - b.emf;
    if v <= 0.0 {
        let g = 1.0 / (b.rrev / b.area + b.rw);
        return (v * g, g);
    }
    // Newton on f(i) = vd(i) + i rw - v, f convex-increasing for i >= 0 after the knee; start from the linear branch
    let mut i = (v - b.vk).max(0.0) / (b.rs / b.area + b.rw);
    for _ in 0..60 {
        let f = vd(b, i) + i * b.rw - v;
        let d = dvd(b, i) + b.rw;
        let ni = (i - f / d).max(0.0);
        if (ni - i).abs() < 1e-13 {
            i = ni;
            break;
        }
        i = ni;
    }
    (i, 1.0 / (dvd(b, i) + b.rw))
}

fn solve(a: &mut Vec<Vec<f64>>, b: &mut Vec<f64>) {
    let n = b.len();
    for c in 0..n {
        let mut p = c;
        for r in c + 1..n {
            if a[r][c].abs() > a[p][c].abs() { p = r; }
        }
        a.swap(c, p);
        b.swap(c, p);
        let d = a[c][c];
        for r in c + 1..n {
            let f = a[r][c] / d;
            if f != 0.0 {
                for k in c..n { a[r][k] -= f * a[c][k]; }
                b[r] -= f * b[c];
            }
        }
    }
    for c in (0..n).rev() {
        let mut s = b[c];
        for k in c + 1..n { s -= a[c][k] * b[k]; }
        b[c] = s / a[c][c];
    }
}

pub struct Out {
    pub isel: f64,
    pub umax_row: f64,  // largest |current| in an unselected crossing on the selected row
    pub umax_col: f64,  // ... on the selected column
    pub umax_oth: f64,  // ... elsewhere
    pub idrv_row: f64,  // selected row driver current
    pub idrv_col: f64,
    pub idrv_other: f64, // sum of |current| of all other drivers
    pub urev: f64,      // largest reverse (leakage) current in any unselected crossing
    pub iters: usize,
    pub ok: bool,
}

/// rows r, cols c; selected (0,0); drv_row[i] / drv_col[j] = Some(V) when driven. brs[i][j].
fn run_one(r: usize, c: usize, brs: &Vec<Vec<Br>>, vs: f64, rd: f64, driven: bool) -> Out {
    let n = r + c;
    let drv: Vec<Option<f64>> = (0..n).map(|k| {
        if k < r {
            if k == 0 { Some(vs) } else if driven { Some(0.0) } else { None }
        } else {
            let j = k - r;
            if j == 0 { Some(0.0) } else if driven { Some(vs) } else { None }
        }
    }).collect();
    let mut v: Vec<f64> = drv.iter().map(|d| d.unwrap_or(0.0)).collect();
    let gmin = 1e-9;
    let mut it = 0;
    let mut ok = false;
    while it < 200 {
        it += 1;
        let mut a = vec![vec![0.0; n]; n];
        let mut f = vec![0.0; n]; // KCL residual (current leaving node)
        for k in 0..n {
            a[k][k] += gmin;
            f[k] += gmin * v[k];
            if let Some(vd_) = drv[k] {
                a[k][k] += 1.0 / rd;
                f[k] += (v[k] - vd_) / rd;
            }
        }
        for i in 0..r {
            for j in 0..c {
                let (cur, g) = branch(&brs[i][j], v[i] - v[r + j]);
                f[i] += cur;
                f[r + j] -= cur;
                a[i][i] += g;
                a[r + j][r + j] += g;
                a[i][r + j] -= g;
                a[r + j][i] -= g;
            }
        }
        let mut dx: Vec<f64> = f.iter().map(|x| -x).collect();
        solve(&mut a, &mut dx);
        // damped step: limit the largest change to 0.3 V
        let m = dx.iter().fold(0.0f64, |s, x| s.max(x.abs()));
        let sc = if m > 0.3 { 0.3 / m } else { 1.0 };
        for k in 0..n { v[k] += sc * dx[k]; }
        if m < 1e-10 { ok = true; break; }
    }
    let mut o = Out { isel: 0.0, umax_row: 0.0, umax_col: 0.0, umax_oth: 0.0, idrv_row: 0.0, idrv_col: 0.0, idrv_other: 0.0, urev: 0.0, iters: it, ok };
    for i in 0..r {
        for j in 0..c {
            let (cur, _) = branch(&brs[i][j], v[i] - v[r + j]);
            if i == 0 && j == 0 { o.isel = cur; continue; }
            if cur < 0.0 { o.urev = o.urev.max(-cur); continue; }
            let a = cur;
            if i == 0 { o.umax_row = o.umax_row.max(a); } else if j == 0 { o.umax_col = o.umax_col.max(a); } else { o.umax_oth = o.umax_oth.max(a); }
        }
    }
    for k in 0..n {
        if let Some(vd_) = drv[k] {
            let cur = (vd_ - v[k]) / rd; // out of the driver into the node
            if k == 0 { o.idrv_row = cur; } else if k == r { o.idrv_col = -cur; } else { o.idrv_other += cur.abs(); }
        }
    }
    o
}

fn envf(k: &str, d: f64) -> f64 { std::env::var(k).ok().and_then(|v| v.parse().ok()).unwrap_or(d) }

pub fn run() {
    let r = envf("MX_R", 64.0) as usize;
    let c = envf("MX_C", 64.0) as usize;
    let turns = envf("MX_N", 2.0);
    let area = envf("MX_AREA", 0.65);
    let vs = envf("MX_V", 1.6);
    let rw = envf("MX_RW", 0.25);
    let rd = envf("MX_RD", 0.025);
    let emf = envf("MX_EMF", 0.0);
    let trials = envf("MX_TRIALS", 20.0) as usize;
    let w = envf("MX_W", 1.0);
    let rrs = envf("MX_RREV", 1.0);
    let thr = envf("MX_THR", 0.21);
    let driven = std::env::var("MX_MODE").map(|m| m != "floating").unwrap_or(true);
    println!("matrix {r}x{c}, {turns} turns, disc {area} cm2 (spread x{w}), Vs {vs} V, winding {rw} ohm, driver {rd} ohm, emf {emf} V, unselected lines {}, rrev x{rrs}, trials {trials}", if driven { "driven" } else { "floating" });
    let mut rng = Rng(0x1234_5678_9ABC_DEF1);
    let mut worst = (f64::MAX, 0.0f64, 0.0f64, 0.0f64, 0.0f64, 0.0f64);
    let mut fails = 0;
    let (mut sum_i, mut sum_row, mut sum_oth, mut sum_drv) = (0.0, 0.0, 0.0, 0.0);
    let mut peak_drv = 0.0f64;
    for t in 0..trials.max(1) {
        let mut brs = vec![vec![Br { area, vk: NOMINAL.vk, rs: NOMINAL.rs, rrev: NOMINAL.rrev * rrs, rw, emf: 0.0 }; c]; r];
        if t > 0 {
            for i in 0..r {
                for j in 0..c {
                    let b = &mut brs[i][j];
                    b.area = area * (1.0 + w * 0.2 * rng.unit());
                    b.vk = NOMINAL.vk * (1.0 + w * 0.1 * rng.unit());
                    b.rs = NOMINAL.rs * (1.0 + w * 0.3 * rng.unit());
                    b.rrev = NOMINAL.rrev * rrs * (1.0 + w * 0.5 * rng.unit());
                    b.rw = rw * (1.0 + w * 0.2 * rng.unit());
                }
            }
        }
        brs[0][0].emf = emf;
        let o = run_one(r, c, &brs, vs, rd, driven);
        if !o.ok { fails += 1; continue; }
        let mmf_sel = turns * o.isel;
        let mmf_u = turns * o.umax_row.max(o.umax_col).max(o.umax_oth);
        if mmf_sel < worst.0 { worst = (mmf_sel, mmf_u, o.umax_row, o.umax_col, o.umax_oth, o.idrv_row); }
        sum_i += o.isel;
        sum_row += o.umax_row;
        sum_oth += o.umax_oth;
        sum_drv += o.idrv_other;
        peak_drv = peak_drv.max(o.idrv_other);
        if t == 0 {
            println!("nominal: selected {:.3} A = {:.2} At ({:.1} x threshold); unselected FORWARD (toward switching): selected row {:.2e} A, selected column {:.2e} A, elsewhere {:.2e} A = {:.4} At ({:.2} % of threshold); largest reverse leakage {:.2e} A ({:.2} At)",
                o.isel, mmf_sel, mmf_sel / thr, o.umax_row, o.umax_col, o.umax_oth, mmf_u, 100.0 * mmf_u / thr, o.urev, turns * o.urev);
            println!("         selected row driver {:.3} A, selected column driver {:.3} A, other drivers together {:.3} A; Newton {} iterations", o.idrv_row, o.idrv_col, o.idrv_other, o.iters);
        }
    }
    let n = (trials.max(1) - fails) as f64;
    println!("spread x{w}: {} of {} solved; mean selected {:.3} A; worst selected mmf {:.2} At; worst unselected forward {:.4} At ({:.2} % thr; row {:.2e} A, col {:.2e} A, other {:.2e} A) at that trial; mean other-driver current {:.3} A (peak {:.3})",
        trials.max(1) - fails, trials.max(1), sum_i / n, worst.0, worst.1, 100.0 * worst.1 / thr, worst.2, worst.3, worst.4, sum_drv / n, peak_drv);
    let _ = (sum_row, sum_oth);
}
