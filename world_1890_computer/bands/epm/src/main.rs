//! Empirical pseudopotential band structure of diamond-structure Si and Ge (Cohen and Bergstresser 1966, local form factors).
//! No dependencies: plane-wave Hamiltonian H(k)_GG' = (2pi/a)^2 |k+G|^2 delta + V^S(|G-G'|^2) cos((G-G').tau), tau = a/8 (1,1,1),
//! real symmetric, diagonalised with cyclic Jacobi rotations.  Energies in Ry, printed in eV relative to the valence band top.
//! Usage: epm si|ge [cutoff |G|^2 in (2pi/a)^2, default 20]   -> CSV on stdout (path L - Gamma - X - W - K - Gamma), summary on stderr.
use std::f64::consts::PI;
const RY: f64 = 13.605693;
struct Mat { a0_bohr: f64, v3: f64, v8: f64, v11: f64 }
fn jacobi(mut a: Vec<Vec<f64>>) -> Vec<f64> {
    let n = a.len();
    for _sweep in 0..60 {
        let mut off = 0.0;
        for i in 0..n { for j in 0..i { off += a[i][j] * a[i][j]; } }
        if off < 1e-22 { break; }
        for p in 0..n { for q in p + 1..n {
            if a[p][q].abs() < 1e-14 { continue; }
            let th = (a[q][q] - a[p][p]) / (2.0 * a[p][q]);
            let t = th.signum() / (th.abs() + (th * th + 1.0).sqrt());
            let t = if th == 0.0 { 1.0 } else { t };
            let c = 1.0 / (t * t + 1.0).sqrt(); let s = t * c;
            for k in 0..n { let (akp, akq) = (a[k][p], a[k][q]); a[k][p] = c * akp - s * akq; a[k][q] = s * akp + c * akq; }
            for k in 0..n { let (apk, aqk) = (a[p][k], a[q][k]); a[p][k] = c * apk - s * aqk; a[q][k] = s * apk + c * aqk; }
        } }
    }
    let mut e: Vec<f64> = (0..n).map(|i| a[i][i]).collect();
    e.sort_by(|x, y| x.partial_cmp(y).unwrap());
    e
}
fn main() {
    let args: Vec<String> = std::env::args().collect();
    let m = match args.get(1).map(|s| s.as_str()) {
        Some("si") => Mat { a0_bohr: 10.263, v3: -0.21, v8: 0.04, v11: 0.08 },
        Some("ge") => Mat { a0_bohr: 10.693, v3: -0.23, v8: 0.01, v11: 0.06 },
        _ => { eprintln!("usage: epm si|ge [cutoff]"); return; }
    };
    let cut: i32 = args.get(2).and_then(|s| s.parse().ok()).unwrap_or(20);
    let mut gs: Vec<[i32; 3]> = vec![];
    for h in -6..=6 { for k in -6..=6 { for l in -6..=6 {
        let par = (h & 1, k & 1, l & 1);
        if (par == (0, 0, 0) || par == (1, 1, 1)) && h * h + k * k + l * l <= cut { gs.push([h, k, l]); }
    } } }
    let n = gs.len();
    let unit = (2.0 * PI / m.a0_bohr).powi(2);   // Ry per (2pi/a)^2
    let vff = |d: [i32; 3]| -> f64 {
        let g2 = d[0] * d[0] + d[1] * d[1] + d[2] * d[2];
        let vs = match g2 { 3 => m.v3, 8 => m.v8, 11 => m.v11, _ => 0.0 };
        vs * (PI * (d[0] + d[1] + d[2]) as f64 / 4.0).cos()
    };
    let eig = |k: [f64; 3]| -> Vec<f64> {
        let mut h = vec![vec![0.0; n]; n];
        for i in 0..n {
            let q = [k[0] + gs[i][0] as f64, k[1] + gs[i][1] as f64, k[2] + gs[i][2] as f64];
            h[i][i] = unit * (q[0] * q[0] + q[1] * q[1] + q[2] * q[2]);
            for j in 0..i { let v = vff([gs[i][0] - gs[j][0], gs[i][1] - gs[j][1], gs[i][2] - gs[j][2]]); h[i][j] = v; h[j][i] = v; }
        }
        jacobi(h)
    };
    // valence top at Gamma (band 4, 0-indexed 3)
    let eg = eig([0.0; 3]);
    let vbm0 = eg[3];
    let pts: [(&str, [f64; 3]); 6] = [("L", [0.5, 0.5, 0.5]), ("G", [0.0; 3]), ("X", [1.0, 0.0, 0.0]), ("W", [1.0, 0.5, 0.0]), ("K", [0.75, 0.75, 0.0]), ("G", [0.0; 3])];
    let steps = 24;
    let mut rows: Vec<(String, [f64; 3], Vec<f64>)> = vec![];
    for w in pts.windows(2) {
        for s in 0..steps { let t = s as f64 / steps as f64; let k = [0, 1, 2].map(|i| w[0].1[i] * (1.0 - t) + w[1].1[i] * t); rows.push((if s == 0 { w[0].0.to_string() } else { String::new() }, k, eig(k))); }
    }
    rows.push(("G".into(), [0.0; 3], eg.clone()));
    // also the Delta line to X for the conduction minimum
    let mut vbm = f64::MIN; let mut cbm = f64::MAX; let mut kc = [0.0; 3];
    for (_, _, e) in &rows { vbm = vbm.max(e[3]); }
    for s in 0..=200 { let k = [s as f64 / 200.0, 0.0, 0.0]; let e = eig(k)[4]; if e < cbm { cbm = e; kc = k; } }
    let ex = eig([1.0, 0.0, 0.0]); let el = eig([0.5, 0.5, 0.5]);
    println!("label,kx,ky,kz,b1,b2,b3,b4,b5,b6,b7,b8");
    for (l, k, e) in &rows { print!("{l},{:.4},{:.4},{:.4}", k[0], k[1], k[2]); for b in 0..8 { print!(",{:.4}", (e[b] - vbm) * RY); } println!(); }
    let ev = |e: f64| (e - vbm) * RY;
    eprintln!("plane waves {n} (|G|^2 <= {cut}); VBM at Gamma (path max {:.4} eV above Gamma value)", (vbm - vbm0) * RY);
    eprintln!("Gamma: valence bottom {:.2}; lowest conduction state(s) {:.2} (then {:.2}, {:.2}) eV;  X: lowest conduction {:.2}; L: lowest conduction {:.2}, top valence {:.2} eV",
        ev(eg[0]), ev(eg[4]), ev(eg[5]), ev(eg[7]), ev(ex[4]), ev(el[4]), ev(el[3]));
    let gmin = ev(eg[4]).min(ev(el[4])).min(ev(cbm)).min(ev(ex[4]));
    eprintln!("lowest conduction state over Gamma, L, Delta, X: {:.3} eV above the VBM  (L {:.3}, Delta min {:.3}, Gamma {:.3}, X {:.3})", gmin, ev(el[4]), ev(cbm), ev(eg[4]), ev(ex[4]));
    eprintln!("conduction band minimum on Gamma-X at k = {:.3} (2pi/a) X-fraction, {:.3} eV above the VBM (indirect gap); direct gap at Gamma {:.3} eV", kc[0], ev(cbm), (eg[4] - eg[3]) * RY);
}
