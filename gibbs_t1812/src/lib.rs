//! Gibbs-sampling decipherer for word-halves ciphers. Model and moves: results/t1801/plan.md and round2.md;
//! replica exchange and the frequency-matched start: results/t1812/plan.md.

use std::fmt::Write as _;
use std::str::SplitWhitespace;

pub const UNUSED: u8 = u8::MAX;
const BETA: f64 = 2.0;
const ROLES: usize = 3;

/// xoshiro256**, seeded through splitmix64.
pub struct Rng([u64; 4]);

impl Rng {
    pub fn new(seed: u64) -> Rng {
        let mut x = seed;
        let mut s = [0u64; 4];
        for v in &mut s {
            x = x.wrapping_add(0x9e3779b97f4a7c15);
            let mut z = x;
            z = (z ^ (z >> 30)).wrapping_mul(0xbf58476d1ce4e5b9);
            z = (z ^ (z >> 27)).wrapping_mul(0x94d049bb133111eb);
            *v = z ^ (z >> 31);
        }
        Rng(s)
    }

    fn next(&mut self) -> u64 {
        let s = &mut self.0;
        let out = s[1].wrapping_mul(5).rotate_left(7).wrapping_mul(9);
        let t = s[1] << 17;
        s[2] ^= s[0];
        s[3] ^= s[1];
        s[1] ^= s[2];
        s[0] ^= s[3];
        s[2] ^= t;
        s[3] = s[3].rotate_left(45);
        out
    }

    pub fn unit(&mut self) -> f64 {
        (self.next() >> 11) as f64 * (1.0 / (1u64 << 53) as f64)
    }

    pub fn below(&mut self, n: usize) -> usize {
        ((self.unit() * n as f64) as usize).min(n - 1)
    }

    pub fn shuffle<T>(&mut self, v: &mut [T]) {
        for i in (1..v.len()).rev() {
            v.swap(i, self.below(i + 1));
        }
    }
}

/// Letter trigram model, each order backing off to the one below; natural logs.
pub struct Lm {
    pub a: usize,
    p1: Vec<f64>,
    p2: Vec<f64>,
    p3: Vec<f64>,
}

impl Lm {
    pub fn new(a: usize, text: &[u8]) -> Lm {
        let n = text.len() as f64;
        let mut c1 = vec![0.0f64; a];
        let mut c2 = vec![0.0f64; a * a];
        let mut c3 = vec![0.0f64; a * a * a];
        for (i, &z) in text.iter().enumerate() {
            let z = z as usize;
            c1[z] += 1.0;
            if i >= 1 {
                c2[text[i - 1] as usize * a + z] += 1.0;
            }
            if i >= 2 {
                c3[(text[i - 2] as usize * a + text[i - 1] as usize) * a + z] += 1.0;
            }
        }
        let p1: Vec<f64> = c1.iter().map(|&c| (c + 1.0) / (n + a as f64)).collect();
        let smooth = |counts: &[f64], lower: &dyn Fn(usize) -> f64| {
            let mut out = vec![0.0; counts.len()];
            for (h, row) in counts.chunks(a).enumerate() {
                let total: f64 = row.iter().sum();
                for z in 0..a {
                    out[h * a + z] = (row[z] + BETA * lower(h * a + z)) / (total + BETA);
                }
            }
            out
        };
        let p2 = smooth(&c2, &|i| p1[i % a]);
        let p3 = smooth(&c3, &|i| p2[i % (a * a)]);
        let ln = |v: Vec<f64>| v.into_iter().map(f64::ln).collect();
        Lm { a, p1: ln(p1), p2: ln(p2), p3: ln(p3) }
    }

    /// Log-probability of the letter `z` after `have` letters of context, the nearest one `h1`.
    #[inline]
    fn lp(&self, have: u8, h0: usize, h1: usize, z: usize) -> f64 {
        match have {
            0 => self.p1[z],
            1 => self.p2[h1 * self.a + z],
            _ => self.p3[(h0 * self.a + h1) * self.a + z],
        }
    }

    pub fn sequence(&self, letters: &[u8]) -> f64 {
        let mut s = 0.0;
        let (mut h0, mut h1, mut have) = (0, 0, 0u8);
        for &z in letters {
            let z = z as usize;
            s += self.lp(have, h0, h1, z);
            h0 = h1;
            h1 = z;
            have = (have + 1).min(2);
        }
        s
    }
}

pub struct Problem {
    pub lm: Lm,
    pub alphabet: Vec<char>,
    pub alpha: f64,
    pub p_end: f64,
    pub glyphs: usize,
    /// Prior probability of a two-part split; None leaves the split term out.
    pub q: Option<f64>,
    pub role: Vec<u8>,
    pub len: Vec<usize>,
    /// Per word type, the splits it may take, each a list of unit ids.
    pub options: Vec<Vec<Vec<u32>>>,
    /// Word type of each written word, in text order.
    pub words: Vec<u32>,
}

#[derive(Clone, PartialEq, Debug)]
pub struct State {
    pub choice: Vec<u32>,
    /// Letter of each unit, UNUSED for a unit no chosen split holds.
    pub key: Vec<u8>,
}

#[derive(Clone, Copy)]
pub struct Joint {
    pub lm: f64,
    pub crp: f64,
    pub prior: f64,
}

impl Joint {
    pub fn total(&self) -> f64 {
        self.lm + self.crp + self.prior
    }
}

/// Cumulative log rising factorials, so that no gamma function is needed.
pub struct Tables {
    /// restaurant[n] = ln Gamma(alpha + n) - ln Gamma(alpha)
    restaurant: Vec<f64>,
    /// unit[len][n] = ln Gamma(alpha P0 + n) - ln Gamma(alpha P0)
    unit: Vec<Vec<f64>>,
}

impl Tables {
    pub fn new(p: &Problem) -> Tables {
        let longest = p.options.iter().flatten().map(Vec::len).max().unwrap_or(1);
        let most = p.words.len() * longest + 1;
        let rising = |base: f64| {
            let mut v = Vec::with_capacity(most + 1);
            let mut s = 0.0;
            v.push(0.0);
            for i in 0..most {
                s += (base + i as f64).ln();
                v.push(s);
            }
            v
        };
        let mut unit = vec![Vec::new(); p.len.iter().max().map_or(0, |&l| l + 1)];
        for &l in &p.len {
            if unit[l].is_empty() {
                let p0 = p.p_end * (1.0 - p.p_end).powi(l as i32 - 1) * (p.glyphs as f64).powi(-(l as i32));
                unit[l] = rising(p.alpha * p0);
            }
        }
        Tables { restaurant: rising(p.alpha), unit }
    }
}

impl Problem {
    fn split_prior(&self, parts: usize) -> f64 {
        match self.q {
            None => 0.0,
            Some(q) => if parts == 1 { (1.0 - q).ln() } else { q.ln() },
        }
    }

    pub fn letters(&self, st: &State) -> Vec<u8> {
        let mut out = Vec::new();
        for &t in &self.words {
            for &u in &self.options[t as usize][st.choice[t as usize] as usize] {
                out.push(st.key[u as usize]);
            }
        }
        out
    }

    /// The joint log-probability of a state, counted from scratch.
    pub fn joint(&self, tab: &Tables, st: &State) -> Joint {
        let a = self.lm.a;
        let mut n_u = vec![0usize; self.role.len()];
        let mut n_rc = vec![0usize; ROLES * a];
        let mut prior = 0.0;
        for &t in &self.words {
            let opt = &self.options[t as usize][st.choice[t as usize] as usize];
            prior += self.split_prior(opt.len());
            for &u in opt {
                let u = u as usize;
                n_u[u] += 1;
                n_rc[self.role[u] as usize * a + st.key[u] as usize] += 1;
            }
        }
        let mut crp = 0.0;
        for &n in &n_rc {
            crp -= tab.restaurant[n];
        }
        for (u, &n) in n_u.iter().enumerate() {
            if n > 0 {
                crp += tab.unit[self.len[u]][n];
            }
        }
        Joint { lm: self.lm.sequence(&self.letters(st)), crp, prior }
    }

    pub fn random_state(&self, rng: &mut Rng) -> State {
        let choice: Vec<u32> = self.options.iter().map(|o| {
            if o.len() == 1 {
                0
            } else if rng.unit() < self.q.unwrap_or(0.5) {
                1 + rng.below(o.len() - 1) as u32
            } else {
                0
            }
        }).collect();
        let mut used = vec![false; self.role.len()];
        for (t, o) in self.options.iter().enumerate() {
            for &u in &o[choice[t] as usize] {
                used[u as usize] = true;
            }
        }
        let key = used.iter().map(|&on| if on { rng.below(self.lm.a) as u8 } else { UNUSED }).collect();
        State { choice, key }
    }

    /// A random state's splits, with letters matched to the model's unigram frequencies: the units in
    /// use, most written first (ties in random order), each take the letter whose share of the unit's
    /// role is furthest below its frequency (ties: the more frequent letter).
    pub fn frequency_state(&self, rng: &mut Rng) -> State {
        let mut st = self.random_state(rng);
        let a = self.lm.a;
        let mut n_u = vec![0usize; self.role.len()];
        for &t in &self.words {
            for &u in &self.options[t as usize][st.choice[t as usize] as usize] {
                n_u[u as usize] += 1;
            }
        }
        let mut units: Vec<usize> = (0..self.role.len()).filter(|&u| n_u[u] > 0).collect();
        rng.shuffle(&mut units);
        units.sort_by_key(|&u| std::cmp::Reverse(n_u[u]));
        let freq: Vec<f64> = self.lm.p1.iter().map(|&x| x.exp()).collect();
        let mut letters: Vec<usize> = (0..a).collect();
        letters.sort_by(|&x, &y| freq[y].total_cmp(&freq[x]));
        let mut total = [0usize; ROLES];
        for &u in &units {
            total[self.role[u] as usize] += n_u[u];
        }
        let mut given = vec![0usize; ROLES * a];
        for &u in &units {
            let r = self.role[u] as usize;
            let short = |c: usize| freq[c] * total[r] as f64 - given[r * a + c] as f64;
            let mut best = letters[0];
            for &c in &letters[1..] {
                if short(c) > short(best) {
                    best = c;
                }
            }
            given[r * a + best] += n_u[u];
            st.key[u] = best as u8;
        }
        st
    }
}

/// The stretches of text whose trigram terms depend on the letters being sampled. An item >= 0 is a
/// fixed letter, an item < 0 the variable -(item + 1).
#[derive(Default)]
struct Block {
    items: Vec<i32>,
    /// (first item, end item, letters of context available, the two context letters)
    segs: Vec<(usize, usize, u8, usize, usize)>,
}

impl Block {
    fn eval(&self, lm: &Lm, vals: &[usize]) -> f64 {
        let mut s = 0.0;
        for &(from, to, have, h0, h1) in &self.segs {
            let (mut have, mut h0, mut h1) = (have, h0, h1);
            for &it in &self.items[from..to] {
                let z = if it >= 0 { it as usize } else { vals[(-it - 1) as usize] };
                s += lm.lp(have, h0, h1, z);
                h0 = h1;
                h1 = z;
                have = (have + 1).min(2);
            }
        }
        s
    }
}

pub struct Sampler<'a> {
    pub p: &'a Problem,
    pub tab: Tables,
    pub st: State,
    /// Swap proposals per unit in use in each sweep.
    pub swaps: usize,
    /// Text positions of each word type.
    tokens: Vec<Vec<u32>>,
    n_u: Vec<usize>,
    /// Word types whose chosen split holds each unit.
    users: Vec<Vec<u32>>,
    n_rc: Vec<usize>,
}

impl<'a> Sampler<'a> {
    pub fn new(p: &'a Problem, st: State) -> Sampler<'a> {
        let mut tokens = vec![Vec::new(); p.options.len()];
        for (i, &t) in p.words.iter().enumerate() {
            tokens[t as usize].push(i as u32);
        }
        let mut n_u = vec![0; p.role.len()];
        let mut users = vec![Vec::new(); p.role.len()];
        let mut n_rc = vec![0; ROLES * p.lm.a];
        for (t, o) in p.options.iter().enumerate() {
            for &u in &o[st.choice[t] as usize] {
                let u = u as usize;
                let m = tokens[t].len();
                n_u[u] += m;
                if users[u].last() != Some(&(t as u32)) {
                    users[u].push(t as u32);
                }
                n_rc[p.role[u] as usize * p.lm.a + st.key[u] as usize] += m;
            }
        }
        Sampler { p, tab: Tables::new(p), st, swaps: 0, tokens, n_u, users, n_rc }
    }

    fn units_of(&self, token: usize) -> &'a [u32] {
        let t = self.p.words[token] as usize;
        &self.p.options[t][self.st.choice[t] as usize]
    }

    /// Lays out the text around the given word positions (sorted). `fill` writes the items of one of
    /// those words; the words between and around them keep their current letters.
    fn block(&self, at: &[u32], mut fill: impl FnMut(usize, &mut Vec<i32>), b: &mut Block) {
        b.items.clear();
        b.segs.clear();
        let n = self.p.words.len();
        let key = &self.st.key;
        let mut i = 0;
        while i < at.len() {
            let mut j = i;
            // Within three words the trigram windows of two occurrences may overlap.
            while j + 1 < at.len() && at[j + 1] - at[j] <= 3 {
                j += 1;
            }
            let (first, last) = (at[i] as usize, at[j] as usize);
            let mut before = [0usize; 2];
            let mut have = 0;
            let mut w = first;
            while have < 2 && w > 0 {
                w -= 1;
                for &u in self.units_of(w).iter().rev() {
                    if have < 2 {
                        before[1 - have] = key[u as usize] as usize;
                        have += 1;
                    }
                }
            }
            let from = b.items.len();
            let mut next = i;
            for w in first..=last {
                if next <= j && at[next] as usize == w {
                    fill(w, &mut b.items);
                    next += 1;
                } else {
                    b.items.extend(self.units_of(w).iter().map(|&u| key[u as usize] as i32));
                }
            }
            let mut after = 0;
            let mut w = last + 1;
            while after < 2 && w < n {
                for &u in self.units_of(w) {
                    if after < 2 {
                        b.items.push(key[u as usize] as i32);
                        after += 1;
                    }
                }
                w += 1;
            }
            b.segs.push((from, b.items.len(), have as u8, before[0], before[1]));
            i = j + 1;
        }
    }

    /// Resamples one unit's letter given everything else.
    fn move_unit(&mut self, u: usize, temp: f64, rng: &mut Rng, b: &mut Block) -> bool {
        let p = self.p;
        let a = p.lm.a;
        let mut at: Vec<u32> = self.users[u].iter().flat_map(|&t| self.tokens[t as usize].iter().copied()).collect();
        at.sort_unstable();
        self.block(&at, |w, items| {
            items.extend(self.units_of(w).iter().map(|&v| if v as usize == u { -1 } else { self.st.key[v as usize] as i32 }));
        }, b);
        let n = self.n_u[u];
        let row = p.role[u] as usize * a;
        let old = self.st.key[u] as usize;
        self.n_rc[row + old] -= n;
        let scores: Vec<f64> = (0..a).map(|c| {
            let seen = self.n_rc[row + c];
            b.eval(&p.lm, &[c]) - (self.tab.restaurant[seen + n] - self.tab.restaurant[seen])
        }).collect();
        let c = draw(&scores, temp, rng);
        self.n_rc[row + c] += n;
        self.st.key[u] = c as u8;
        c != old
    }

    /// Proposes exchanging the letters of two units and accepts by the Metropolis rule.
    fn move_swap(&mut self, u: usize, v: usize, temp: f64, rng: &mut Rng, b: &mut Block) -> bool {
        let p = self.p;
        let a = p.lm.a;
        let (cu, cv) = (self.st.key[u] as usize, self.st.key[v] as usize);
        if cu == cv {
            return false;
        }
        let mut at: Vec<u32> = [u, v].iter().flat_map(|&x| &self.users[x]).flat_map(|&t| self.tokens[t as usize].iter().copied()).collect();
        at.sort_unstable();
        at.dedup();
        self.block(&at, |w, items| {
            items.extend(self.units_of(w).iter().map(|&x| match x as usize {
                x if x == u => -1,
                x if x == v => -2,
                x => self.st.key[x] as i32,
            }));
        }, b);
        let (nu, nv) = (self.n_u[u], self.n_u[v]);
        let (ru, rv) = (p.role[u] as usize * a, p.role[v] as usize * a);
        // The restaurant counts the exchange touches; two units of one role share theirs.
        let mut touched = [ru + cu, ru + cv, rv + cv, rv + cu];
        touched.sort_unstable();
        let restaurants = |s: &Self| (0..4).filter(|&i| i == 0 || touched[i] != touched[i - 1]).map(|i| s.tab.restaurant[s.n_rc[touched[i]]]).sum::<f64>();
        let before = b.eval(&p.lm, &[cu, cv]) - restaurants(self);
        self.n_rc[ru + cu] -= nu;
        self.n_rc[ru + cv] += nu;
        self.n_rc[rv + cv] -= nv;
        self.n_rc[rv + cu] += nv;
        let gain = b.eval(&p.lm, &[cv, cu]) - restaurants(self) - before;
        let take = if temp == 0.0 { gain > 1e-9 } else { gain >= 0.0 || rng.unit() < (gain / temp).exp() };
        if take {
            self.st.key[u] = cv as u8;
            self.st.key[v] = cu as u8;
        } else {
            self.n_rc[ru + cu] += nu;
            self.n_rc[ru + cv] -= nu;
            self.n_rc[rv + cv] += nv;
            self.n_rc[rv + cu] -= nv;
        }
        take
    }

    /// Resamples one word type's split together with the letters of the units no other word holds.
    fn move_split(&mut self, t: usize, temp: f64, rng: &mut Rng, b: &mut Block) -> bool {
        let p = self.p;
        let a = p.lm.a;
        let m = self.tokens[t].len();
        let was_choice = self.st.choice[t] as usize;
        let was: Vec<(usize, u8)> = p.options[t][was_choice].iter().map(|&u| (u as usize, self.st.key[u as usize])).collect();
        for &(u, c) in &was {
            self.n_u[u] -= m;
            self.n_rc[p.role[u] as usize * a + c as usize] -= m;
            self.users[u].retain(|&x| x as usize != t);
            if self.n_u[u] == 0 {
                self.st.key[u] = UNUSED;
            }
        }
        let at = std::mem::take(&mut self.tokens[t]);
        let mut scores = Vec::new();
        let mut picks: Vec<(usize, usize)> = Vec::new();
        for (o, opt) in p.options[t].iter().enumerate() {
            let fresh: Vec<usize> = opt.iter().map(|&u| u as usize).filter(|&u| self.n_u[u] == 0).collect();
            self.block(&at, |_, items| {
                items.extend(opt.iter().map(|&u| {
                    match fresh.iter().position(|&f| f == u as usize) {
                        Some(k) => -(k as i32) - 1,
                        None => self.st.key[u as usize] as i32,
                    }
                }));
            }, b);
            let mut base = m as f64 * p.split_prior(opt.len());
            for &u in opt {
                let u = u as usize;
                let tab = &self.tab.unit[p.len[u]];
                base += tab[self.n_u[u] + m] - tab[self.n_u[u]];
            }
            let mut vals = vec![0usize; fresh.len()];
            for code in 0..a.pow(fresh.len() as u32) {
                let mut rest = code;
                for v in &mut vals {
                    *v = rest % a;
                    rest /= a;
                }
                let mut s = base + b.eval(&p.lm, &vals);
                for &u in opt {
                    let u = u as usize;
                    let c = match fresh.iter().position(|&f| f == u) {
                        Some(k) => vals[k],
                        None => self.st.key[u] as usize,
                    };
                    let seen = self.n_rc[p.role[u] as usize * a + c];
                    s -= self.tab.restaurant[seen + m] - self.tab.restaurant[seen];
                }
                scores.push(s);
                picks.push((o, code));
            }
        }
        let (o, mut code) = picks[draw(&scores, temp, rng)];
        self.st.choice[t] = o as u32;
        for &u in &p.options[t][o] {
            let u = u as usize;
            if self.n_u[u] == 0 {
                self.st.key[u] = (code % a) as u8;
                code /= a;
            }
            self.n_u[u] += m;
            self.n_rc[p.role[u] as usize * a + self.st.key[u] as usize] += m;
            self.users[u].push(t as u32);
        }
        self.tokens[t] = at;
        o != was_choice || was.iter().any(|&(u, c)| self.st.key[u] != c)
    }

    /// One pass over every unit in use, then the swap proposals, then every word type with a choice
    /// of split.
    pub fn sweep(&mut self, temp: f64, rng: &mut Rng) -> bool {
        let mut b = Block::default();
        let mut changed = false;
        let mut units: Vec<usize> = (0..self.p.role.len()).filter(|&u| self.n_u[u] > 0).collect();
        rng.shuffle(&mut units);
        for &u in &units {
            if self.n_u[u] > 0 {
                changed |= self.move_unit(u, temp, rng, &mut b);
            }
        }
        let n = units.len();
        if n > 1 {
            for _ in 0..self.swaps * n {
                let i = rng.below(n);
                let j = rng.below(n - 1);
                let j = if j >= i { j + 1 } else { j };
                changed |= self.move_swap(units[i], units[j], temp, rng, &mut b);
            }
        }
        let mut types: Vec<usize> = (0..self.p.options.len()).filter(|&t| self.p.options[t].len() > 1).collect();
        rng.shuffle(&mut types);
        for t in types {
            changed |= self.move_split(t, temp, rng, &mut b);
        }
        changed
    }
}

/// Draws an index with probability proportional to exp(score / temp); temp 0 takes the first best.
fn draw(scores: &[f64], temp: f64, rng: &mut Rng) -> usize {
    let mut best = 0;
    for (i, &s) in scores.iter().enumerate() {
        if s > scores[best] {
            best = i;
        }
    }
    if temp == 0.0 {
        return best;
    }
    let top = scores[best];
    let weights: Vec<f64> = scores.iter().map(|&s| ((s - top) / temp).exp()).collect();
    let mut left = rng.unit() * weights.iter().sum::<f64>();
    for (i, &w) in weights.iter().enumerate() {
        left -= w;
        if left < 0.0 {
            return i;
        }
    }
    best
}

#[derive(Clone, Copy)]
pub struct Schedule {
    /// Annealing sweeps, the temperature falling geometrically from `t0` to 1.
    pub sweeps: usize,
    pub t0: f64,
    /// Sweeps at temperature 1.
    pub hold: usize,
    /// Most argmax sweeps run from the best state seen.
    pub greedy: usize,
    pub seed: u64,
    /// Swap proposals per unit in use in each sweep.
    pub swaps: usize,
    /// Above 1: that many replicas exchange states, and `sweeps + hold` sweeps are run by each.
    pub replicas: usize,
    /// Highest temperature of the replica ladder.
    pub tmax: f64,
    /// Start from a frequency-matched key.
    pub frequency: bool,
}

pub struct Outcome {
    pub state: State,
    pub joint: Joint,
    pub best_sweep: usize,
    pub greedy_sweeps: usize,
    /// Exchanges accepted and offered.
    pub exchanges: (usize, usize),
}

/// The temperatures of `k` replicas, geometric from 1 to `tmax`.
pub fn ladder(k: usize, tmax: f64) -> Vec<f64> {
    (0..k).map(|i| tmax.powf(i as f64 / (k - 1) as f64)).collect()
}

/// Offers each pair of neighbor rungs `(r, r + 1)`, `r` from `parity` in steps of 2, an exchange of
/// replicas by the Metropolis rule. `order[r]` is the replica at rung `r`, `joints` is per replica.
pub fn exchange(temps: &[f64], order: &mut [usize], joints: &[f64], parity: usize, rng: &mut Rng) -> (usize, usize) {
    let (mut taken, mut tried) = (0, 0);
    for r in (parity..temps.len().saturating_sub(1)).step_by(2) {
        let x = (joints[order[r + 1]] - joints[order[r]]) * (1.0 / temps[r] - 1.0 / temps[r + 1]);
        tried += 1;
        if x >= 0.0 || rng.unit() < x.exp() {
            order.swap(r, r + 1);
            taken += 1;
        }
    }
    (taken, tried)
}

pub fn solve(p: &Problem, init: Option<State>, sch: Schedule, mut trace: impl FnMut(usize, f64, f64)) -> Outcome {
    let mut rng = Rng::new(sch.seed);
    let begin = |rng: &mut Rng| if sch.frequency { p.frequency_state(rng) } else { p.random_state(rng) };
    let start = init.clone().unwrap_or_else(|| begin(&mut rng));
    let mut s = Sampler::new(p, start);
    s.swaps = sch.swaps;
    let mut best = (p.joint(&s.tab, &s.st), s.st.clone(), 0);
    let mut exchanges = (0, 0);
    let single = if sch.replicas > 1 { 0 } else { sch.sweeps + sch.hold };
    if sch.replicas > 1 {
        let temps = ladder(sch.replicas, sch.tmax);
        let mut all = vec![s];
        for _ in 1..sch.replicas {
            let start = init.clone().unwrap_or_else(|| begin(&mut rng));
            let mut s = Sampler::new(p, start);
            s.swaps = sch.swaps;
            let j = p.joint(&s.tab, &s.st);
            if j.total() > best.0.total() {
                best = (j, s.st.clone(), 0);
            }
            all.push(s);
        }
        let mut order: Vec<usize> = (0..sch.replicas).collect();
        let mut joints = vec![0.0; sch.replicas];
        for i in 0..sch.sweeps + sch.hold {
            for (rung, &temp) in temps.iter().enumerate() {
                let s = &mut all[order[rung]];
                s.sweep(temp, &mut rng);
                let j = p.joint(&s.tab, &s.st);
                joints[order[rung]] = j.total();
                if j.total() > best.0.total() {
                    best = (j, s.st.clone(), i + 1);
                }
            }
            trace(i + 1, 1.0, joints[order[0]]);
            let (taken, tried) = exchange(&temps, &mut order, &joints, i % 2, &mut rng);
            exchanges = (exchanges.0 + taken, exchanges.1 + tried);
        }
        s = all.swap_remove(0);
    }
    for i in 0..single {
        let temp = if i + 1 < sch.sweeps {
            sch.t0.powf(1.0 - i as f64 / (sch.sweeps - 1) as f64)
        } else {
            1.0
        };
        s.sweep(temp, &mut rng);
        let j = p.joint(&s.tab, &s.st);
        trace(i + 1, temp, j.total());
        if j.total() > best.0.total() {
            best = (j, s.st.clone(), i + 1);
        }
    }
    let best_sweep = best.2;
    let mut s = Sampler::new(p, best.1);
    s.swaps = sch.swaps;
    let mut greedy_sweeps = 0;
    while greedy_sweeps < sch.greedy {
        greedy_sweeps += 1;
        if !s.sweep(0.0, &mut rng) {
            break;
        }
    }
    let joint = p.joint(&s.tab, &s.st);
    Outcome { state: s.st, joint, best_sweep, greedy_sweeps, exchanges }
}

fn next<'a, T: std::str::FromStr>(it: &mut SplitWhitespace<'a>) -> Result<T, String> {
    let tok = it.next().ok_or("input ends early")?;
    tok.parse().map_err(|_| format!("bad token {tok:?}"))
}

fn tag(it: &mut SplitWhitespace, want: &str) -> Result<(), String> {
    match it.next() {
        Some(t) if t == want => Ok(()),
        t => Err(format!("expected {want}, got {t:?}")),
    }
}

/// Reads a problem, its schedule with the optional `X swaps`, `R replicas tmax` and `F` (frequency
/// start), and, after `I 1`, a state.
pub fn parse(input: &str) -> Result<(Problem, Schedule, Option<State>), String> {
    let it = &mut input.split_whitespace();
    tag(it, "A")?;
    let alphabet: Vec<char> = it.next().ok_or("no alphabet")?.chars().collect();
    let a = alphabet.len();
    if a >= UNUSED as usize {
        return Err("alphabet too large".into());
    }
    tag(it, "T")?;
    let text = it.next().ok_or("no training text")?.chars()
        .map(|c| alphabet.iter().position(|&x| x == c).map(|i| i as u8).ok_or(format!("letter {c} not in alphabet")))
        .collect::<Result<Vec<u8>, _>>()?;
    tag(it, "P")?;
    let (alpha, p_end, glyphs, q): (f64, f64, usize, f64) = (next(it)?, next(it)?, next(it)?, next(it)?);
    tag(it, "U")?;
    let nu: usize = next(it)?;
    let (mut role, mut len) = (Vec::with_capacity(nu), Vec::with_capacity(nu));
    for _ in 0..nu {
        let r: u8 = next(it)?;
        let l: usize = next(it)?;
        if r as usize >= ROLES || l == 0 {
            return Err("bad unit".into());
        }
        role.push(r);
        len.push(l);
    }
    tag(it, "Y")?;
    let nt: usize = next(it)?;
    let mut options = Vec::with_capacity(nt);
    for _ in 0..nt {
        let no: usize = next(it)?;
        let mut opts = Vec::with_capacity(no);
        for _ in 0..no {
            let k: usize = next(it)?;
            let ids = (0..k).map(|_| next::<u32>(it)).collect::<Result<Vec<_>, _>>()?;
            if k == 0 || ids.iter().any(|&u| u as usize >= nu) {
                return Err("bad split".into());
            }
            // A split move counts each of its units once.
            if no > 1 && ids.iter().enumerate().any(|(i, u)| ids[..i].contains(u)) {
                return Err("a unit repeats within a split that can move".into());
            }
            if no > 1 && ids.iter().enumerate().any(|(i, &u)| ids[..i].iter().any(|&v| role[v as usize] == role[u as usize])) {
                return Err("two units of one role within a split that can move".into());
            }
            opts.push(ids);
        }
        if opts.is_empty() {
            return Err("word type without a split".into());
        }
        options.push(opts);
    }
    tag(it, "W")?;
    let nw: usize = next(it)?;
    let words = (0..nw).map(|_| next::<u32>(it)).collect::<Result<Vec<_>, _>>()?;
    let mut held = vec![false; nt];
    for &t in &words {
        *held.get_mut(t as usize).ok_or("word of unknown type")? = true;
    }
    if held.contains(&false) {
        return Err("word type without a word".into());
    }
    tag(it, "S")?;
    let mut sch = Schedule { sweeps: next(it)?, t0: next(it)?, hold: next(it)?, greedy: next(it)?, seed: next(it)?, swaps: 0, replicas: 1, tmax: 1.0, frequency: false };
    loop {
        match it.next() {
            Some("X") => sch.swaps = next(it)?,
            Some("R") => {
                sch.replicas = next(it)?;
                sch.tmax = next(it)?;
                if sch.replicas < 2 || sch.tmax < 1.0 {
                    return Err("bad replica ladder".into());
                }
            }
            Some("F") => sch.frequency = true,
            Some("I") => break,
            t => return Err(format!("expected X, R, F or I, got {t:?}")),
        }
    }
    let given: u8 = next(it)?;
    let state = if given == 1 {
        let choice = (0..nt).map(|_| next::<u32>(it)).collect::<Result<Vec<_>, _>>()?;
        if choice.iter().zip(&options).any(|(&c, o)| c as usize >= o.len()) {
            return Err("state picks an unknown split".into());
        }
        let key = (0..nu).map(|_| {
            let c: i32 = next(it)?;
            if c < -1 || c >= a as i32 {
                return Err("state has an unknown letter".into());
            }
            Ok(if c < 0 { UNUSED } else { c as u8 })
        }).collect::<Result<Vec<_>, String>>()?;
        for (t, o) in options.iter().enumerate() {
            if o[choice[t] as usize].iter().any(|&u| key[u as usize] == UNUSED) {
                return Err("state leaves a used unit without a letter".into());
            }
        }
        Some(State { choice, key })
    } else {
        None
    };
    let q = if q < 0.0 { None } else { Some(q) };
    let lm = Lm::new(a, &text);
    Ok((Problem { lm, alphabet, alpha, p_end, glyphs, q, role, len, options, words }, sch, state))
}

/// The report: joint log-probability, key, split of each word type and decoded letters.
pub fn render(p: &Problem, st: &State, j: Joint, best_sweep: usize, greedy_sweeps: usize) -> String {
    let mut out = String::new();
    let _ = writeln!(out, "joint {:?}", j.total());
    let _ = writeln!(out, "parts {:?} {:?} {:?}", j.lm, j.crp, j.prior);
    let _ = writeln!(out, "sweeps {best_sweep} {greedy_sweeps}");
    let row = |name: &str, v: Vec<i64>| format!("{name} {}\n", v.iter().map(i64::to_string).collect::<Vec<_>>().join(" "));
    out += &row("choice", st.choice.iter().map(|&c| c as i64).collect());
    out += &row("key", st.key.iter().map(|&c| if c == UNUSED { -1 } else { c as i64 }).collect());
    let letters: String = p.letters(st).iter().map(|&c| p.alphabet[c as usize]).collect();
    let _ = writeln!(out, "letters {letters}");
    out
}
