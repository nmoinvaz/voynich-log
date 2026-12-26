// On a problem small enough to enumerate, the sampler at temperature 1 must visit each state as
// often as the joint probability says.

use gibbs_t1841::*;
use std::collections::HashMap;

fn flat_text() -> Vec<u8> {
    // A short text keeps the letter model flat; a sharp one leaves modes that rarely exchange.
    (0..40).map(|i| [0u8, 1, 0, 2, 1, 1, 0][i % 7]).collect()
}

fn tiny(q: f64) -> Problem {
    // Units: 0 W"ab", 1 P"a", 2 S"b", 3 W"c", 4 W"ac", 5 S"c".
    let options = vec![vec![vec![0], vec![1, 2]], vec![vec![3]], vec![vec![4], vec![1, 5]]];
    Problem {
        lm: Lm::new(3, &flat_text()),
        alphabet: vec!['x', 'y', 'z'],
        alpha: 0.7,
        p_end: 0.5,
        glyphs: 3,
        q: Some(q),
        role: vec![0, 1, 2, 0, 0, 2],
        len: vec![2, 1, 1, 1, 2, 1],
        oprior: Problem::default_priors(Some(q), &options),
        options,
        words: vec![0, 1, 2, 0, 0, 1, 2, 1, 0],
        priors: false,
    }
}

fn spaced() -> Problem {
    // Units: 0 W"a", 1 W"b", 2 P"a", 3 S"b", 4 W"ab", 5 W"aa".
    // "ab" may be one unit, a prefix and a suffix, or two words; "a" a word or a lone prefix;
    // "aa" one unit or the word "a" twice.
    let options = vec![vec![vec![4], vec![2, 3], vec![0, 1]], vec![vec![0], vec![2]], vec![vec![0, 0], vec![5]]];
    let ln = |v: &[f64]| v.iter().map(|x| x.ln()).collect::<Vec<f64>>();
    Problem {
        lm: Lm::new(3, &flat_text()),
        alphabet: vec!['x', 'y', 'z'],
        alpha: 0.7,
        p_end: 0.5,
        glyphs: 2,
        q: Some(0.5),
        role: vec![0, 0, 1, 2, 0, 0],
        len: vec![1, 1, 1, 1, 2, 2],
        options,
        words: vec![0, 1, 2, 0, 1, 0, 2],
        oprior: vec![ln(&[0.6, 0.3, 0.1]), ln(&[0.8, 0.2]), ln(&[0.5, 0.5])],
        priors: true,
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
        let mut on: Vec<usize> = choice.iter().enumerate().flat_map(|(t, &c)| p.options[t][c as usize].iter().map(|&u| u as usize)).collect();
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

fn check(name: &str, p: &Problem, swaps: usize) {
    let exact = posterior(p);
    let mut rng = Rng::new(1801);
    let start = p.random_state(&mut rng);
    let mut s = Sampler::new(p, start);
    s.swaps = swaps;
    let sweeps = 3_200_000;
    let mut seen: HashMap<(Vec<u32>, Vec<u8>), f64> = HashMap::new();
    for _ in 0..sweeps {
        s.sweep(1.0, &mut rng);
        *seen.entry((s.st.choice.clone(), s.st.key.clone())).or_default() += 1.0 / sweeps as f64;
    }
    assert!(seen.keys().all(|k| exact.contains_key(k)), "{name}: the sampler left the state space");
    let tv: f64 = exact.iter().map(|(k, &v)| (v - seen.get(k).copied().unwrap_or(0.0)).abs()).sum::<f64>() / 2.0;
    println!("{name}, swaps {swaps}: {} states, total variation {tv:.4}", exact.len());
    assert!(tv < 0.01, "{name}: total variation {tv}");
}

#[test]
fn sampler_matches_the_exact_posterior() {
    for (q, swaps) in [(0.5, 0), (0.2, 0), (0.5, 1), (0.2, 1)] {
        check(&format!("q {q}"), &tiny(q), swaps);
    }
}

#[test]
fn sampler_matches_the_exact_posterior_with_spaces() {
    for swaps in [0, 1] {
        check("spaced", &spaced(), swaps);
    }
}
