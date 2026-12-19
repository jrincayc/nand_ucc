//! Maps a NAND/DFF netlist (nandgen text format) onto inhibit/OR cores and counts cores.
//!
//! Model (see ../COMPUTER_COUNT.md):
//! * every gate takes one clock phase; a flip-flop is not a separate part: the state bit circulates through
//!   its next-state logic, so every register loop has the same length T phases (T even);
//! * NOT x = inh(ONE, x); NAND(a,b) = OR(NOT a, NOT b); AND(a,b) = inh(a, inh(a,b));
//!   NAND(NOT x, NOT y) = OR(x, y); NOT(NAND(a,b)) = AND(a,b);
//! * paths are balanced with delay (pass) cores, a core can drive two receivers, more needs buffer cores,
//!   a constant-ONE core can serve two NOT inputs.
use std::collections::HashMap;

#[derive(Clone, Copy, PartialEq, Debug)]
enum Op {
    Src,
    Not,
    Nand,
    Or,
    And,
    Gone,
}

struct Node {
    op: Op,
    ins: Vec<usize>,
    level: usize,
}

fn cost(op: Op) -> (usize, usize, usize) {
    // (depth, cores, ONE inputs)
    match op {
        Op::Not => (1, 1, 1),
        Op::Nand => (2, 3, 2),
        Op::Or => (1, 1, 0),
        Op::And => (2, 3, 0), // two inhibit cores and one delay core
        _ => (0, 0, 0),
    }
}

pub fn run(path: &str, peephole: bool) {
    let text = std::fs::read_to_string(path).expect("netlist");
    let mut nsrc = 0usize;
    let mut dff_d: Vec<usize> = vec![];
    let mut gates: Vec<(usize, usize, usize)> = vec![];
    let mut ndff = 0;
    let mut nin = 0;
    for line in text.lines() {
        let t: Vec<&str> = line.split_whitespace().collect();
        if t.len() == 2 && t[0] == "in" {
            nin = t[1].parse().unwrap();
        } else if t.len() == 2 && t[0] == "dff" {
            ndff = t[1].parse().unwrap();
        } else if t.len() == 3 && t[1] == "<=" {
            dff_d.push(t[2][1..].parse().unwrap());
        } else if t.len() == 5 && t[2] == "NAND" {
            gates.push((t[0][1..].parse().unwrap(), t[3][1..].parse().unwrap(), t[4][1..].parse().unwrap()));
        }
    }
    nsrc = nsrc.max(nin + ndff);
    let first = gates.iter().map(|g| g.0).min().unwrap();
    assert_eq!(first, nsrc, "wires below the first gate should be inputs and flip-flop outputs");
    let total = gates.iter().map(|g| g.0).max().unwrap() + 1;
    let mut nodes: Vec<Node> = (0..total).map(|_| Node { op: Op::Src, ins: vec![], level: 0 }).collect();
    for &(w, a, b) in &gates {
        nodes[w] = if a == b { Node { op: Op::Not, ins: vec![a], level: 0 } } else { Node { op: Op::Nand, ins: vec![a, b], level: 0 } };
    }
    let uses = |nodes: &Vec<Node>| {
        let mut f = vec![0usize; nodes.len()];
        for n in nodes.iter() {
            if n.op != Op::Gone {
                for &i in &n.ins {
                    f[i] += 1;
                }
            }
        }
        for &d in &dff_d {
            f[d] += 1;
        }
        f
    };
    if peephole {
        // NAND(NOT x, NOT y) with single-use NOTs -> OR(x, y)
        let f = uses(&nodes);
        for w in first..total {
            if nodes[w].op == Op::Nand {
                let (u, v) = (nodes[w].ins[0], nodes[w].ins[1]);
                if nodes[u].op == Op::Not && nodes[v].op == Op::Not && f[u] == 1 && f[v] == 1 {
                    let (x, y) = (nodes[u].ins[0], nodes[v].ins[0]);
                    nodes[w] = Node { op: Op::Or, ins: vec![x, y], level: 0 };
                    nodes[u].op = Op::Gone;
                    nodes[v].op = Op::Gone;
                }
            }
        }
        // NOT(NAND(a,b)) with single-use NAND -> AND(a,b)
        let f = uses(&nodes);
        for w in first..total {
            if nodes[w].op == Op::Not {
                let u = nodes[w].ins[0];
                if nodes[u].op == Op::Nand && f[u] == 1 {
                    let ins = nodes[u].ins.clone();
                    nodes[w] = Node { op: Op::And, ins, level: 0 };
                    nodes[u].op = Op::Gone;
                }
            }
        }
    }
    // levels (gates are in topological order by wire number)
    for w in first..total {
        if nodes[w].op == Op::Gone {
            continue;
        }
        let (d, _, _) = cost(nodes[w].op);
        let m = nodes[w].ins.iter().map(|&i| nodes[i].level).max().unwrap();
        nodes[w].level = m + d;
    }
    let f = uses(&nodes);
    // sinks: flip-flop inputs, and gates nobody uses (outputs)
    let mut sinks: Vec<usize> = dff_d.clone();
    for w in first..total {
        if nodes[w].op != Op::Gone && f[w] == 0 {
            sinks.push(w);
        }
    }
    let tmax = sinks.iter().map(|&s| nodes[s].level).max().unwrap();
    let t = tmax + tmax % 2;
    // cores
    let (mut gate_cores, mut one_uses) = (0usize, 0usize);
    let mut count: HashMap<String, usize> = HashMap::new();
    for w in first..total {
        let op = nodes[w].op;
        if op == Op::Gone {
            continue;
        }
        let (_, c, o) = cost(op);
        gate_cores += c;
        one_uses += o;
        *count.entry(format!("{op:?}")).or_insert(0) += 1;
    }
    // delay chains and fan-out buffers
    let mut slack_taps: Vec<Vec<usize>> = vec![vec![]; total]; // per source: slack of each consumer
    for w in first..total {
        if nodes[w].op == Op::Gone {
            continue;
        }
        let (d, _, _) = cost(nodes[w].op);
        let need = nodes[w].level - d;
        for &i in &nodes[w].ins {
            slack_taps[i].push(need - nodes[i].level);
        }
    }
    for &s in &sinks {
        // the sink value must arrive at t (flip-flop loop length); an output gate is read at its own level
        slack_taps[s].push(t - nodes[s].level);
    }
    let (mut delay_cores, mut buffers) = (0usize, 0usize);
    for s in 0..total {
        if nodes[s].op == Op::Gone || slack_taps[s].is_empty() {
            continue;
        }
        let smax = *slack_taps[s].iter().max().unwrap();
        delay_cores += smax;
        for k in 0..=smax {
            let n_k = slack_taps[s].iter().filter(|&&x| x == k).count();
            let fo = n_k + usize::from(k < smax);
            if fo > 2 {
                buffers += fo - 2;
            }
        }
    }
    let ones = (one_uses + 1) / 2;
    let sum = gate_cores + delay_cores + buffers + ones;
    println!("netlist {path}: {nin} inputs, {ndff} flip-flops, {} gates, peephole {}", gates.len(), if peephole { "on" } else { "off" });
    let mut ks: Vec<_> = count.iter().collect();
    ks.sort();
    println!("  mapped nodes: {}", ks.iter().map(|(k, v)| format!("{k} {v}")).collect::<Vec<_>>().join(", "));
    println!("  register loop length T = {t} phases (longest path {tmax})");
    println!("  cores: gates {gate_cores}, delay {delay_cores}, fan-out buffers {buffers}, constant ONE {ones} (for {one_uses} ONE inputs)");
    println!("  total {sum} cores");
    for (ph, name) in [(14.0, "35.7 kHz"), (28.0, "17.9 kHz"), (56.0, "8.9 kHz")] {
        let tick = t as f64 * ph;
        println!("  clock {name} (phase {ph} us): tick {:.2} ms = {:.0} ticks/s", tick / 1000.0, 1e6 / tick);
    }
}
