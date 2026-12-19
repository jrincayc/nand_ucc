//! Coincident-current memory plane: sense output from the book's equation 23.3 (Goodman, ch. 23)
//!   ONE  : V1 - 2 Vnz - (n-2) Vd       ZERO : Vz - 2 Vnz + (n-2) Vd      (mV, worst case)
//! Core numbers: General Ceramics S-1 ferrite, size 294 (book table 23.2):
//!   V1 (read-disturbed ONE) 120 mV, Vz (ZERO) 9 mV, Vnz (half-selected, uncancelled) 8 mV, delta Vd 0.5 mV.
//! The model in net.rs gives the same half-select noise for ONEs and ZEROs, so these numbers are used instead.

struct Core {
    v1: f64,
    vz: f64,
    vnz: f64,
    vd: f64,
}

fn out(c: &Core, n: f64) -> (f64, f64) {
    (c.v1 - 2.0 * c.vnz - (n - 2.0) * c.vd, c.vz - 2.0 * c.vnz + (n - 2.0) * c.vd)
}

/// Largest n with ONE >= ratio * ZERO (ZERO taken as its absolute value, at least the selected-core part).
fn max_n(c: &Core, ratio: f64) -> f64 {
    let mut n = 4.0;
    while n < 2000.0 {
        let (o, z) = out(c, n);
        if o < ratio * z.abs().max(1e-9) || o <= 0.0 {
            return n - 1.0;
        }
        n += 1.0;
    }
    n
}

pub fn run() {
    let book = Core { v1: 120.0, vz: 9.0, vnz: 8.0, vd: 0.5 };
    println!("Book core (S-1, size 294): V1 {} mV, Vz {} mV, Vnz {} mV, delta {} mV", book.v1, book.vz, book.vnz, book.vd);
    println!("\nplane   n x n   ONE out   ZERO out   ratio   planes for 32768 bits");
    for n in [16.0, 32.0, 48.0, 64.0, 80.0, 96.0, 128.0] {
        let (o, z) = out(&book, n);
        let ratio = if z > 0.0 { o / z } else { f64::INFINITY };
        println!("        {n:3} x {n:3}  {o:7.1}   {z:7.1}   {:>6}   {:.0}", if ratio.is_finite() { format!("{ratio:.1}") } else { "inf".into() }, (32768.0f64 / (n * n)).ceil());
    }
    println!("\nlargest plane side with ONE >= 2 x ZERO, for a worse core (delta noise and ZERO output grow):");
    println!("  delta mV \\ Vz mV    9      15     25     40");
    for vd in [0.2, 0.5, 1.0, 2.0, 4.0] {
        let row: Vec<String> = [9.0, 15.0, 25.0, 40.0].iter().map(|&vz| format!("{:5.0}", max_n(&Core { vz, vd, ..Core { v1: 120.0, vz, vnz: 8.0, vd } }, 2.0))).collect();
        println!("  {vd:4.1}               {}", row.join("  "));
    }
    // energy budget of the sense path
    println!("\nsense path energy budget (assumed numbers marked *):");
    let (v1net, _) = out(&book, 64.0);
    let iw = 0.3; // * full-select current of a small ferrite core, A (not read from the book)
    let ip = 0.1 * iw; // sense current limited to 10% of one half-select: it flows through every core of the plane
    let t = 1.0e-6; // read pulse, about the core switching time (book: 1.25 us)
    let e_sense = v1net * 1e-3 * ip * t;
    let e_logic = 0.21 * 0.32e-6; // F0 x switching flux of the logic core (MID in main.rs)
    println!("  net ONE output at 64x64: {v1net:.0} mV");
    println!("  *sense current limit (10% of Iw = {iw} A): {:.0} mA", ip * 1000.0);
    println!("  energy the plane can hand to the sense wire: about {:.1} nJ", e_sense * 1e9);
    println!("  energy to switch one logic core (F0 x flux): {:.0} nJ", e_logic * 1e9);
    println!("  gain needed before a logic core can be driven: about {:.0}x (power), so a small first-stage core and 1 or 2 amplifier stages", e_logic / e_sense);
    println!("  a diode in the sense loop cannot work: signal {v1net:.0} mV per turn, diode knee 200 to 430 mV");
}
