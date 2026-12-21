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
    pub diode: Vec<Diode>, // per loop
    pub k: Vec<f64>, // forward drop multiplier, per loop
    pub r: Vec<f64>,
    pub l: Vec<f64>,
    pub phi: Vec<f64>,  // irreversible flux
    pub psi: Vec<f64>,  // reversible flux
    pub i: Vec<f64>,    // loop currents
    pub emf: Vec<f64>,  // injected source emf per loop (V), e.g. a sense wire
    pub mult: Vec<f64>, // identical cores represented by one entry (emf only; mmf is per core)
    v: Vec<f64>,        // diode voltages
}

impl Net {
    pub fn new(cores: Vec<Core>, loops: Vec<Vec<(usize, f64)>>, diode: Diode, k: f64, r: f64, l: f64) -> Self {
        let (n, m) = (cores.len(), loops.len());
        Net { cores, loops, diode: vec![diode; m], k: vec![k; m], r: vec![r; m], l: vec![l; m], phi: vec![0.0; n], psi: vec![0.0; n], i: vec![0.0; m], emf: vec![0.0; m], mult: vec![1.0; n], v: vec![0.0; m] }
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
        let mut i = self.i.clone();
        let mut v = self.v.clone();
        for _sweep in 0..40 {
            let mut change: f64 = 0.0;
            for (m, w) in self.loops.iter().enumerate() {
                for &(c, n) in w {
                    mmf[c] -= n * i[m];
                }
                let diode = self.diode[m];
                let cap = diode.farads();
                let residual = |x: f64| {
                    let vd = diode.volts(x, self.k[m]);
                    let cur = x + cap * (vd - self.v[m]) / dt;
                    let mut e = self.emf[m] - vd - self.r[m] * cur - self.l[m] * (cur - self.i[m]) / dt;
                    for &(c, n) in w {
                        let core = &self.cores[c];
                        let f = mmf[c] + n * cur;
                        let new = core.switched(self.phi[c], f, dt) + core.reversible(f);
                        e -= n * self.mult[c] * (new - self.phi[c] - self.psi[c]) / dt;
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
