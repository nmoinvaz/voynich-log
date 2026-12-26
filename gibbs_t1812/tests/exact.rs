// On a problem small enough to enumerate, the sampler at temperature 1 must visit each state as
// often as the joint probability says.

use gibbs_t1812::*;
use std::collections::HashMap;

fn tiny(q: f64) -> Problem {
    // Units: 0 W"ab", 1 P"a", 2 S"b", 3 W"c", 4 W"ac", 5 S"c".
    // A short text keeps the letter model flat; a sharp one leaves modes that rarely exchange.
    let text: Vec<u8> = (0..40).map(|i| [0u8, 1, 0, 2, 1, 1, 0][i % 7]).collect();
    Problem {
        lm: Lm::new(3, &text),
        alphabet: vec!['x', 'y', 'z'],
        alpha: 0.7,
        p_end: 0.5,
        glyphs: 3,
        q: Some(q),
        role: vec![0, 1, 2, 0, 0, 2],
        len: vec![2, 1, 1, 1, 2, 1],
        options: vec![vec![vec![0], vec![1, 2]], vec![vec![3]], vec![vec![4], vec![1, 5]]],
        words: vec![0, 1, 2, 0, 0, 1, 2, 1, 0],
    }
}

/// Every state, with its probability.
fn posterior(p: &Problem) -> HashMap<(Vec<u32>, Vec<u8>), f64> {
    let tab = Tables::new(p);
    let mut out = HashMap::new();
    let a = p.lm.a;
    let n: Vec<usize> = p.options.iter().map(Vec::len).collect();
    for code in 0..n.iter().product::<usize>() {
        let mut rest = code;
        let choice: Vec<u32> = n.iter().map(|&k| { let c = rest % k; rest /= k; c as u32 }).collect();
        let used: Vec<usize> = choice.iter().enumerate().flat_map(|(t, &c)| p.options[t][c as usize].iter().map(|&u| u as usize)).collect();
        let mut on: Vec<usize> = used.clone();
        on.sort();
        on.dedup();
        for letters in 0..a.pow(on.len() as u32) {
            let mut rest = letters;
            let mut key = vec![UNUSED; p.role.len()];
            for &u in &on {
                key[u] = (rest % a) as u8;
                rest /= a;
            }
            let st = State { choice: choice.clone(), key };
            let j = p.joint(&tab, &st).total();
            out.insert((st.choice, st.key), j.exp());
        }
    }
    let z: f64 = out.values().sum();
    out.values_mut().for_each(|v| *v /= z);
    out
}

#[test]
fn sampler_matches_the_exact_posterior() {
    for (q, swaps) in [(0.5, 0), (0.2, 0), (0.5, 1), (0.2, 1)] {
        let p = tiny(q);
        let exact = posterior(&p);
        let mut rng = Rng::new(1801);
        let start = p.random_state(&mut rng);
        let mut s = Sampler::new(&p, start);
        s.swaps = swaps;
        let sweeps = 3_200_000;
        let mut seen: HashMap<(Vec<u32>, Vec<u8>), f64> = HashMap::new();
        for _ in 0..sweeps {
            s.sweep(1.0, &mut rng);
            *seen.entry((s.st.choice.clone(), s.st.key.clone())).or_default() += 1.0 / sweeps as f64;
        }
        assert!(seen.keys().all(|k| exact.contains_key(k)), "the sampler left the state space");
        let tv: f64 = exact.iter().map(|(k, &v)| (v - seen.get(k).copied().unwrap_or(0.0)).abs()).sum::<f64>() / 2.0;
        println!("q {q}, swaps {swaps}: {} states, total variation {tv:.4}", exact.len());
        assert!(tv < 0.01, "total variation {tv}");
    }
}

/// Total variation of each rung's visits from the posterior raised to 1 / temperature. `always`
/// replaces the Metropolis rule with an exchange that always accepts.
fn replica_distances(q: f64, always: bool) -> Vec<f64> {
    let p = tiny(q);
    let exact = posterior(&p);
    let temps = ladder(3, 3.0);
    let mut rng = Rng::new(1812);
    let mut all: Vec<Sampler> = temps.iter().map(|_| {
        let start = p.random_state(&mut rng);
        let mut s = Sampler::new(&p, start);
        s.swaps = 1;
        s
    }).collect();
    let mut order = vec![0, 1, 2];
    let mut joints = vec![0.0; 3];
    let sweeps = 1_600_000;
    let mut seen: Vec<HashMap<(Vec<u32>, Vec<u8>), f64>> = vec![HashMap::new(); 3];
    for i in 0..sweeps {
        for (rung, &temp) in temps.iter().enumerate() {
            let s = &mut all[order[rung]];
            s.sweep(temp, &mut rng);
            joints[order[rung]] = p.joint(&s.tab, &s.st).total();
            *seen[rung].entry((s.st.choice.clone(), s.st.key.clone())).or_default() += 1.0 / sweeps as f64;
        }
        if always {
            let r = i % 2;
            order.swap(r, r + 1);
        } else {
            exchange(&temps, &mut order, &joints, i % 2, &mut rng);
        }
    }
    temps.iter().zip(&seen).map(|(&temp, seen)| {
        let mut want: HashMap<_, f64> = exact.iter().map(|(k, &v)| (k, v.powf(1.0 / temp))).collect();
        let z: f64 = want.values().sum();
        want.values_mut().for_each(|v| *v /= z);
        assert!(seen.keys().all(|k| want.contains_key(k)), "the sampler left the state space");
        want.iter().map(|(&k, &v)| (v - seen.get(k).copied().unwrap_or(0.0)).abs()).sum::<f64>() / 2.0
    }).collect()
}

#[test]
fn replica_exchange_keeps_every_rung_on_its_tempered_posterior() {
    for q in [0.5, 0.2] {
        let tv = replica_distances(q, false);
        println!("q {q}, exchange: total variation per rung {tv:.4?}");
        assert!(tv.iter().all(|&d| d < 0.01), "total variation {tv:?}");
    }
}

#[test]
fn exchange_that_always_accepts_is_caught() {
    for q in [0.5, 0.2] {
        let tv = replica_distances(q, true);
        println!("q {q}, always exchange: total variation per rung {tv:.4?}");
        assert!(tv[0] >= 0.01, "total variation {tv:?}");
    }
}

#[test]
fn frequency_start_is_a_valid_state_fixed_by_the_seed() {
    let p = tiny(0.5);
    let st = p.frequency_state(&mut Rng::new(3));
    assert!(st == p.frequency_state(&mut Rng::new(3)));
    for (t, o) in p.options.iter().enumerate() {
        assert!(o[st.choice[t] as usize].iter().all(|&u| st.key[u as usize] != UNUSED));
    }
}
