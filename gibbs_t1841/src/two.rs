//! Stage 2: a key in which a unit may hold two letters. Model and moves: results/t1818/plan.md.

use std::fmt::Write as _;

use super::{draw, Problem, Rng, State, Tables, ROLES, UNUSED};

pub struct Schedule2 {
    pub penalty: f64,
    pub t0: f64,
    pub sweeps: usize,
    pub hold: usize,
    pub greedy: usize,
}

#[derive(Clone)]
struct Key {
    first: Vec<u8>,
    /// UNUSED for a unit with one letter.
    second: Vec<u8>,
    /// Letter of each unit token, in text order.
    txt: Vec<u8>,
}

struct Two<'a> {
    p: &'a Problem,
    tab: Tables,
    penalty: f64,
    /// Unit of each unit token.
    units: Vec<usize>,
    at: Vec<Vec<usize>>,
    split_prior: f64,
    k: Key,
    /// Tokens of each (unit, letter) pair.
    n_uc: Vec<usize>,
    n_rc: Vec<usize>,
}

/// Change in the letter term and in the key term.
#[derive(Clone, Copy)]
struct Delta {
    lm: f64,
    crp: f64,
}

fn accept(gain: f64, temp: f64, rng: &mut Rng) -> bool {
    if temp == 0.0 {
        gain > 1e-9
    } else {
        gain >= 0.0 || rng.unit() < (gain / temp).exp()
    }
}

impl<'a> Two<'a> {
    fn new(p: &'a Problem, penalty: f64, choice: &[u32], k: Key) -> Two<'a> {
        let a = p.lm.a;
        let mut units = Vec::new();
        let mut split_prior = 0.0;
        for &t in &p.words {
            let opt = &p.options[t as usize][choice[t as usize] as usize];
            split_prior += p.oprior[t as usize][choice[t as usize] as usize];
            units.extend(opt.iter().map(|&u| u as usize));
        }
        let mut at = vec![Vec::new(); p.role.len()];
        let mut n_uc = vec![0; p.role.len() * a];
        let mut n_rc = vec![0; ROLES * a];
        for (i, &u) in units.iter().enumerate() {
            at[u].push(i);
            n_uc[u * a + k.txt[i] as usize] += 1;
            n_rc[p.role[u] as usize * a + k.txt[i] as usize] += 1;
        }
        Two { p, tab: Tables::new(p), penalty, units, at, split_prior, k, n_uc, n_rc }
    }

    fn joint(&self) -> (f64, f64, f64) {
        let a = self.p.lm.a;
        let mut crp = 0.0;
        for &n in &self.n_rc {
            crp -= self.tab.restaurant[n];
        }
        for (i, &n) in self.n_uc.iter().enumerate() {
            if n > 0 {
                crp += self.tab.unit[self.p.len[i / a]][n];
            }
        }
        let two = self.k.second.iter().filter(|&&c| c != UNUSED).count();
        (self.p.lm.sequence(&self.k.txt), crp, self.split_prior - self.penalty * two as f64)
    }

    fn total(&self) -> f64 {
        let (lm, crp, prior) = self.joint();
        lm + crp + prior
    }

    /// The trigram terms that hold the letter at `i`.
    fn window(&self, i: usize) -> f64 {
        let t = &self.k.txt;
        let mut s = 0.0;
        for j in i..(i + 3).min(t.len()) {
            let h0 = if j >= 2 { t[j - 2] as usize } else { 0 };
            let h1 = if j >= 1 { t[j - 1] as usize } else { 0 };
            s += self.p.lm.lp(j.min(2) as u8, h0, h1, t[j] as usize);
        }
        s
    }

    fn set(&mut self, i: usize, c: usize) -> Delta {
        let old = self.k.txt[i] as usize;
        if old == c {
            return Delta { lm: 0.0, crp: 0.0 };
        }
        let a = self.p.lm.a;
        let u = self.units[i];
        let row = self.p.role[u] as usize * a;
        let before = self.window(i);
        self.k.txt[i] = c as u8;
        let lm = self.window(i) - before;
        let unit = &self.tab.unit[self.p.len[u]];
        let r = &self.tab.restaurant;
        let (uo, un) = (self.n_uc[u * a + old], self.n_uc[u * a + c]);
        let (ro, rn) = (self.n_rc[row + old], self.n_rc[row + c]);
        let crp = unit[un + 1] - unit[un] + unit[uo - 1] - unit[uo] - (r[rn + 1] - r[rn]) - (r[ro - 1] - r[ro]);
        self.n_uc[u * a + old] -= 1;
        self.n_uc[u * a + c] += 1;
        self.n_rc[row + old] -= 1;
        self.n_rc[row + c] += 1;
        Delta { lm, crp }
    }

    fn set_all(&mut self, at: &[usize], c: usize) -> f64 {
        let mut s = 0.0;
        for &i in at {
            let d = self.set(i, c);
            s += d.lm + d.crp;
        }
        s
    }

    /// Resamples the letter shared by the tokens `at`, never taking `banned`. Returns the letter.
    fn relabel(&mut self, at: &[usize], banned: u8, temp: f64, rng: &mut Rng, changed: &mut bool) -> u8 {
        let cur = self.k.txt[at[0]] as usize;
        let scores: Vec<f64> = (0..self.p.lm.a).map(|c| {
            if c == banned as usize {
                return f64::NEG_INFINITY;
            }
            let s = self.set_all(at, c);
            self.set_all(at, cur);
            s
        }).collect();
        let mut c = draw(&scores, temp, rng);
        if temp == 0.0 && scores[c] <= 1e-9 {
            c = cur;
        }
        self.set_all(at, c);
        *changed |= c != cur;
        c as u8
    }

    /// Proposes a second letter for a unit that has one.
    fn add(&mut self, u: usize, temp: f64, rng: &mut Rng, changed: &mut bool) {
        let at = self.at[u].clone();
        let one = self.k.first[u] as usize;
        let mut best: Option<(f64, usize, Vec<u8>)> = None;
        for two in (0..self.p.lm.a).filter(|&c| c != one) {
            let mut gain = -self.penalty;
            for &i in &at {
                let d = self.set(i, two);
                if d.lm > 0.0 {
                    gain += d.lm + d.crp;
                } else {
                    self.set(i, one);
                }
            }
            for _ in 0..2 {
                for &i in &at {
                    let was = self.k.txt[i] as usize;
                    let d = self.set(i, if was == one { two } else { one });
                    if d.lm + d.crp > 1e-9 {
                        gain += d.lm + d.crp;
                    } else {
                        self.set(i, was);
                    }
                }
            }
            let held = at.iter().filter(|&&i| self.k.txt[i] as usize == two).count();
            if held > 0 && held < at.len() && best.as_ref().map_or(true, |b| gain > b.0) {
                best = Some((gain, two, at.iter().map(|&i| self.k.txt[i]).collect()));
            }
            self.set_all(&at, one);
        }
        if let Some((gain, two, letters)) = best {
            if accept(gain, temp, rng) {
                for (&i, &c) in at.iter().zip(&letters) {
                    self.set(i, c as usize);
                }
                self.k.second[u] = two as u8;
                *changed = true;
            }
        }
    }

    fn move_two(&mut self, u: usize, temp: f64, rng: &mut Rng, changed: &mut bool) {
        let at = self.at[u].clone();
        for &i in &at {
            let was = self.k.txt[i];
            let other = if was == self.k.first[u] { self.k.second[u] } else { self.k.first[u] };
            let d = self.set(i, other as usize);
            let gain = d.lm + d.crp;
            let take = if temp == 0.0 { gain > 1e-9 } else { rng.unit() * (1.0 + (-gain / temp).exp()) < 1.0 };
            if take {
                *changed = true;
            } else {
                self.set(i, was as usize);
            }
        }
        for slot in 0..2 {
            let (mine, banned) = if slot == 0 { (self.k.first[u], self.k.second[u]) } else { (self.k.second[u], self.k.first[u]) };
            let group: Vec<usize> = at.iter().copied().filter(|&i| self.k.txt[i] == mine).collect();
            if group.is_empty() {
                continue;
            }
            let c = self.relabel(&group, banned, temp, rng, changed);
            if slot == 0 {
                self.k.first[u] = c;
            } else {
                self.k.second[u] = c;
            }
        }
        // drop one of the two letters
        let letters: Vec<u8> = at.iter().map(|&i| self.k.txt[i]).collect();
        let restore = |s: &mut Self| {
            for (&i, &c) in at.iter().zip(&letters) {
                s.set(i, c as usize);
            }
        };
        let mut gains = [0.0; 2];
        for (slot, &c) in [self.k.first[u], self.k.second[u]].iter().enumerate() {
            gains[slot] = self.set_all(&at, c as usize) + self.penalty;
            restore(self);
        }
        let slot = usize::from(gains[1] > gains[0]);
        if accept(gains[slot], temp, rng) {
            let c = [self.k.first[u], self.k.second[u]][slot];
            self.set_all(&at, c as usize);
            self.k.first[u] = c;
            self.k.second[u] = UNUSED;
            *changed = true;
        }
    }

    fn sweep(&mut self, temp: f64, rng: &mut Rng) -> bool {
        let mut changed = false;
        let mut units: Vec<usize> = (0..self.p.role.len()).filter(|&u| !self.at[u].is_empty()).collect();
        rng.shuffle(&mut units);
        for u in units {
            if self.k.second[u] == UNUSED {
                let at = self.at[u].clone();
                self.k.first[u] = self.relabel(&at, UNUSED, temp, rng, &mut changed);
                self.add(u, temp, rng, &mut changed);
            } else {
                self.move_two(u, temp, rng, &mut changed);
            }
        }
        changed
    }
}

/// Runs stage 2 from a one-letter state and returns its report.
pub fn solve(p: &Problem, st: &State, sch: Schedule2, seed: u64, mut trace: impl FnMut(usize, f64, f64, usize)) -> String {
    // its own stream, so that stage 2 from a stored stage 1 state repeats the full run
    let mut rng = Rng::new(seed ^ 0x7431_3831_385f_7332);
    let k = Key { first: st.key.clone(), second: vec![UNUSED; st.key.len()], txt: p.letters(st) };
    let mut s = Two::new(p, sch.penalty, &st.choice, k);
    let mut best = (s.total(), s.k.clone(), 0);
    let all = sch.sweeps + sch.hold;
    for i in 0..all {
        let temp = if i + 1 < sch.sweeps {
            sch.t0.powf(1.0 - i as f64 / (sch.sweeps - 1) as f64)
        } else {
            1.0
        };
        s.sweep(temp, &mut rng);
        let j = s.total();
        trace(i + 1, temp, j, s.k.second.iter().filter(|&&c| c != UNUSED).count());
        if j > best.0 {
            best = (j, s.k.clone(), i + 1);
        }
    }
    let mut s = Two::new(p, sch.penalty, &st.choice, best.1);
    let mut greedy = 0;
    while greedy < sch.greedy {
        greedy += 1;
        if !s.sweep(0.0, &mut rng) {
            break;
        }
    }
    let (lm, crp, prior) = s.joint();
    let mut out = String::new();
    let _ = writeln!(out, "joint {:?}", lm + crp + prior);
    let _ = writeln!(out, "parts {lm:?} {crp:?} {prior:?}");
    let _ = writeln!(out, "sweeps {} {greedy}", best.2);
    let row = |name: &str, v: Vec<i64>| format!("{name} {}\n", v.iter().map(i64::to_string).collect::<Vec<_>>().join(" "));
    let code = |v: &[u8]| v.iter().map(|&c| if c == UNUSED { -1 } else { c as i64 }).collect();
    out += &row("choice", st.choice.iter().map(|&c| c as i64).collect());
    out += &row("key", code(&s.k.first));
    out += &row("key2", code(&s.k.second));
    let letters: String = s.k.txt.iter().map(|&c| p.alphabet[c as usize]).collect();
    let _ = writeln!(out, "letters {letters}");
    out
}
