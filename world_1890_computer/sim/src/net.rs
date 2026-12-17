//! Small network simulator: cores, diode loops through several windings, and
//! clocked current drivers. One sign convention covers forward transfer, inverse
//! noise and back-loop loading:
//!   mmf on a core  F = sum(turns * loop current) - drive   (positive: towards ONE)
//!   loop emf         = -sum(turns * dflux/dt)
use super::cuox::Diode;

#[derive(Clone, Copy)]
pub struct Core {
    pub flux: f64,       // switching flux, uWb
    pub threshold: f64,  // At
    pub gs: f64,         // At us
    pub squareness: f64, // reversible flux (1-S)/(1+S) at 5*F0
}

impl Core {
    fn switched(&self, old: f64, f: f64, dt: f64) -> f64 {
        let over = if f > self.threshold {
            f - self.threshold
        } else if f < -self.threshold {
            f + self.threshold
        } else {
            0.0
        };
        (old + dt * self.flux * over / self.gs).clamp(0.0, self.flux)
    }
    fn reversible(&self, f: f64) -> f64 {
        let d = self.flux * (1.0 - self.squareness) / (1.0 + self.squareness);
        d * (f / (5.0 * self.threshold)).clamp(-1.0, 1.0)
    }
}

pub struct Net {
    pub cores: Vec<Core>,
    pub loops: Vec<Vec<(usize, f64)>>, // (core, turns) in series with one diode
    pub diode: Diode,
    pub k: f64, // forward drop multiplier
    pub r: f64,
    pub l: f64,
    pub phi: Vec<f64>,  // irreversible flux
    pub psi: Vec<f64>,  // reversible flux
    pub i: Vec<f64>,    // loop currents
    v: Vec<f64>,        // diode voltages
}

impl Net {
    pub fn new(cores: Vec<Core>, loops: Vec<Vec<(usize, f64)>>, diode: Diode, k: f64, r: f64, l: f64) -> Self {
        let (n, m) = (cores.len(), loops.len());
        Net { cores, loops, diode, k, r, l, phi: vec![0.0; n], psi: vec![0.0; n], i: vec![0.0; m], v: vec![0.0; m] }
    }

    /// Advance by `dt`; `drive[c]` is the driver ampere-turns on core c.
    /// Gauss-Seidel over the loops, bisection on each junction current.
    pub fn step(&mut self, drive: &[f64], dt: f64) {
        let mut mmf: Vec<f64> = drive.iter().map(|d| -d).collect();
        for (m, w) in self.loops.iter().enumerate() {
            for &(c, n) in w {
                mmf[c] += n * self.i[m];
            }
        }
        let cap = self.diode.farads();
        let mut i = self.i.clone();
        let mut v = self.v.clone();
        for _sweep in 0..40 {
            let mut change: f64 = 0.0;
            for (m, w) in self.loops.iter().enumerate() {
                for &(c, n) in w {
                    mmf[c] -= n * i[m];
                }
                let residual = |x: f64| {
                    let vd = self.diode.volts(x, self.k);
                    let cur = x + cap * (vd - self.v[m]) / dt;
                    let mut e = -vd - self.r * cur - self.l * (cur - self.i[m]) / dt;
                    for &(c, n) in w {
                        let core = &self.cores[c];
                        let f = mmf[c] + n * cur;
                        let new = core.switched(self.phi[c], f, dt) + core.reversible(f);
                        e -= n * (new - self.phi[c] - self.psi[c]) / dt;
                    }
                    (e, cur, vd)
                };
                let (mut lo, mut hi) = (-1.0, 2.0);
                for _ in 0..34 {
                    let x = 0.5 * (lo + hi);
                    if residual(x).0 > 0.0 {
                        lo = x;
                    } else {
                        hi = x;
                    }
                }
                let (_, cur, vd) = residual(lo);
                change = change.max((cur - i[m]).abs());
                i[m] = cur;
                v[m] = vd;
                for &(c, n) in w {
                    mmf[c] += n * cur;
                }
            }
            if change < 2e-4 {
                break;
            }
        }
        for c in 0..self.cores.len() {
            self.phi[c] = self.cores[c].switched(self.phi[c], mmf[c], dt);
            self.psi[c] = self.cores[c].reversible(mmf[c]);
        }
        self.i = i;
        self.v = v;
    }
}
