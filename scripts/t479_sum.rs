// T479: find sign values v (and a constant) so that letter(word) = (sum of v over its signs + c) mod A reads best.
// Build: rustc -C opt-level=3 -C target-cpu=native t479_sum.rs -o OUT. Input on stdin, see t479_word_sum.py. With a
// true key on input, the beam reports where that key ranks at each step.
use std::io::Read;

const KICKS: usize = 200;
struct Rng(u64);
impl Rng {
    fn next(&mut self) -> u64 { self.0 ^= self.0 << 13; self.0 ^= self.0 >> 7; self.0 ^= self.0 << 17; self.0 }
    fn below(&mut self, n: usize) -> usize { (self.next() % n as u64) as usize }
    fn unit(&mut self) -> f64 { (self.next() >> 11) as f64 / (1u64 << 53) as f64 }
}

struct P {
    a: usize, nv: usize, lambda: f64,
    lp3: Vec<f64>, lp2: Vec<f64>, lp1: Vec<f64>,
    types: Vec<Vec<(usize, usize)>>, // (variable, count); the constant is variable nv - 1
    toks: Vec<usize>, cnt: Vec<usize>,
    aff: Vec<Vec<(usize, usize)>>, // per variable: (type, count)
}

impl P {
    fn letter(&self, t: usize, v: &[u8]) -> usize { self.types[t].iter().map(|&(g, c)| c * v[g] as usize).sum::<usize>() % self.a }
    fn ent(&self, hist: &[usize], tot: usize) -> f64 {
        hist.iter().map(|&m| if m > 0 { m as f64 * (m as f64 / tot as f64).ln() } else { 0.0 }).sum()
    }
    fn tri(&self, l: &[usize]) -> f64 {
        let (a, a2) = (self.a, self.a * self.a);
        let mut h = l[self.toks[0]] * a + l[self.toks[1]];
        let mut s = 0.0;
        for &t in &self.toks[2..] { let i = h * a + l[t]; s += self.lp3[i]; h = i % a2; }
        s
    }
    fn state(&self, v: &[u8]) -> (Vec<usize>, Vec<usize>) {
        let l: Vec<usize> = (0..self.types.len()).map(|t| self.letter(t, v)).collect();
        let mut hist = vec![0; self.a];
        for (t, &x) in l.iter().enumerate() { hist[x] += self.cnt[t]; }
        (l, hist)
    }
    fn fit(&self, l: &[usize], hist: &[usize]) -> f64 { self.tri(l) - self.lambda * self.ent(hist, self.toks.len()) }
    fn shift(&self, var: usize, d: usize, l: &mut [usize], hist: &mut [usize]) {
        for &(t, c) in &self.aff[var] {
            let n = (l[t] + c * d) % self.a;
            hist[l[t]] -= self.cnt[t]; hist[n] += self.cnt[t]; l[t] = n;
        }
    }
    fn descend(&self, v: &mut Vec<u8>) -> f64 {
        let (mut l, mut hist) = self.state(v);
        let mut best = self.fit(&l, &hist);
        loop {
            let mut moved = false;
            for j in 0..self.nv {
                let mut pick = 0;
                for d in 1..self.a {
                    self.shift(j, 1, &mut l, &mut hist);
                    let f = self.fit(&l, &hist);
                    if f > best + 1e-9 { best = f; pick = d; }
                }
                self.shift(j, (1 + pick) % self.a, &mut l, &mut hist);
                if pick > 0 { v[j] = ((v[j] as usize + pick) % self.a) as u8; moved = true; }
            }
            if !moved { return best; }
        }
    }
    fn anneal(&self, restarts: usize, moves: usize, rng: &mut Rng) -> (f64, Vec<u8>) {
        let mut best = (f64::MIN, vec![]);
        let (t0, t1) = (500.0f64, 1.0f64);
        for _ in 0..restarts {
            let mut v: Vec<u8> = (0..self.nv).map(|_| rng.below(self.a) as u8).collect();
            let (mut l, mut hist) = self.state(&v);
            let mut cur = self.fit(&l, &hist);
            let mut rb = (cur, v.clone());
            for m in 0..moves {
                let temp = t0 * (t1 / t0).powf(m as f64 / moves as f64);
                let j = rng.below(self.nv);
                let d = 1 + rng.below(self.a - 1);
                let k = if rng.below(10) == 0 { let k = rng.below(self.nv); if k == j { None } else { Some(k) } } else { None };
                self.shift(j, d, &mut l, &mut hist);
                if let Some(k) = k { self.shift(k, self.a - d, &mut l, &mut hist); }
                let f = self.fit(&l, &hist);
                if f >= cur || rng.unit() < ((f - cur) / temp).exp() {
                    cur = f;
                    v[j] = ((v[j] as usize + d) % self.a) as u8;
                    if let Some(k) = k { v[k] = ((v[k] as usize + self.a - d) % self.a) as u8; }
                    if f > rb.0 { rb = (f, v.clone()); }
                } else {
                    self.shift(j, self.a - d, &mut l, &mut hist);
                    if let Some(k) = k { self.shift(k, d, &mut l, &mut hist); }
                }
            }
            let f = self.descend(&mut rb.1);
            eprintln!("  anneal restart {:.0}", f);
            if f > best.0 { best = (f, rb.1); }
        }
        best
    }
    // fix one value at a time; a word is scored as soon as all its signs have values
    fn beam(&self, width: usize, m: usize, tv: &[u8]) -> (f64, Vec<u8>) {
        let (a, nv) = (self.a, self.nv);
        let m = m.min(self.toks.len());
        let toks = &self.toks[..m];
        let mut set = vec![false; nv];
        let mut order = vec![nv - 1];
        set[nv - 1] = true;
        let full = |t: usize, set: &[bool]| self.types[t].iter().all(|&(g, _)| set[g]);
        while order.len() < nv {
            let g = (0..nv).filter(|&g| !set[g]).max_by_key(|&g| {
                let mut s = set.clone(); s[g] = true;
                let done = toks.iter().filter(|&&t| full(t, &s)).count();
                let uses: usize = self.aff[g].iter().map(|&(t, c)| self.cnt[t] * c).sum();
                let pairs = toks.windows(2).filter(|w| full(w[0], &s) && full(w[1], &s)).count();
                (pairs, done, uses)
            }).unwrap();
            set[g] = true; order.push(g);
        }
        set = vec![false; nv];
        let mut beam: Vec<(f64, Vec<u8>, Vec<usize>)> = vec![(0.0, vec![0; nv], vec![0; a])]; // trigram sum, values, letter counts
        let mut done = 0usize;
        for &g in &order {
            let was: Vec<bool> = toks.iter().map(|&t| full(t, &set)).collect();
            set[g] = true;
            let now: Vec<bool> = toks.iter().map(|&t| full(t, &set)).collect();
            let fresh: Vec<usize> = (0..m).filter(|&p| now[p] && !was[p]).collect();
            done += fresh.len();
            let mut pos: Vec<usize> = fresh.iter().flat_map(|&p| [p, p + 1, p + 2]).filter(|&p| p < m && now[p]).collect();
            pos.sort_unstable(); pos.dedup();
            let ctx = |p: usize, f: &[bool]| if p >= 1 && f[p - 1] { if p >= 2 && f[p - 2] { 3 } else { 2 } } else { 1 };
            let jobs: Vec<(usize, usize, usize)> = pos.iter().map(|&p| (p, ctx(p, &now), if was[p] { ctx(p, &was) } else { 0 })).collect();
            let mut slot = vec![usize::MAX; self.types.len()];
            let mut need: Vec<usize> = vec![];
            for &(p, after, before) in &jobs {
                for i in 0..after.max(before) { let t = toks[p - i]; if slot[t] == usize::MAX { slot[t] = need.len(); need.push(t); } }
            }
            let coef: Vec<usize> = need.iter().map(|&t| self.types[t].iter().find(|x| x.0 == g).map_or(0, |x| x.1)).collect();
            let jobs: Vec<([usize; 3], usize, usize)> = jobs.iter().map(|&(p, after, before)| {
                let mut s = [0; 3];
                for i in 0..after.max(before) { s[i] = slot[toks[p - i]]; }
                (s, after, before)
            }).collect();
            let mut fnew: Vec<(usize, usize)> = vec![];
            for &p in &fresh { fnew.push((slot[toks[p]], 1)); }
            fnew.sort_unstable();
            let mut counts: Vec<(usize, usize)> = vec![];
            for (s, k) in fnew { match counts.last_mut() { Some(x) if x.0 == s => x.1 += k, _ => counts.push((s, k)) } }
            let mut kids: Vec<(f64, f64, u32, u8)> = Vec::with_capacity(beam.len() * a);
            let mut base = vec![0usize; need.len()];
            let mut l = vec![0usize; need.len()];
            let mut hist = vec![0usize; a];
            let at = |l: &[usize], s: &[usize; 3], k: usize| match k {
                3 => self.lp3[(l[s[2]] * a + l[s[1]]) * a + l[s[0]]],
                2 => self.lp2[l[s[1]] * a + l[s[0]]],
                1 => self.lp1[l[s[0]]],
                _ => 0.0,
            };
            for (i, (score, v, h)) in beam.iter().enumerate() {
                for (b, &t) in base.iter_mut().zip(&need) { *b = self.types[t].iter().filter(|x| x.0 != g).map(|&(j, c)| c * v[j] as usize).sum::<usize>() % a; }
                for x in 0..a {
                    for k in 0..need.len() { l[k] = (base[k] + coef[k] * x) % a; }
                    let mut s = *score;
                    for (sl, after, before) in &jobs { s += at(&l, sl, *after) - at(&l, sl, *before); }
                    hist.copy_from_slice(h);
                    for &(sl, k) in &counts { hist[l[sl]] += k; }
                    let rank = if done > 0 { s - self.lambda * self.ent(&hist, done) } else { s };
                    kids.push((rank, s, i as u32, x as u8));
                }
            }
            if kids.len() > width { kids.select_nth_unstable_by(width - 1, |x, y| y.0.total_cmp(&x.0)); kids.truncate(width); }
            kids.sort_by(|x, y| y.0.total_cmp(&x.0));
            beam = kids.iter().map(|&(_, s, i, x)| {
                let p = &beam[i as usize];
                let mut v = p.1.clone(); v[g] = x;
                let mut h = p.2.clone();
                for &(sl, k) in &counts { h[self.letter(need[sl], &v)] += k; }
                (s, v, h)
            }).collect();
            if !tv.is_empty() {
                let rank = beam.iter().position(|b| (0..nv).all(|j| !set[j] || b.1[j] == tv[j]));
                eprintln!("  step var {} words {} true key rank {:?}", g, done, rank);
            }
        }
        let mut best = (f64::MIN, vec![]);
        for (_, v, _) in beam.iter().take(20) {
            let mut v = v.clone();
            let f = self.descend(&mut v);
            if f > best.0 { best = (f, v); }
        }
        self.kick(best)
    }
    // reset one to four values at random, descend again, keep what improves
    fn kick(&self, mut best: (f64, Vec<u8>)) -> (f64, Vec<u8>) {
        let mut rng = Rng(479_479_479);
        let mut stale = 0;
        while stale < KICKS {
            let mut v = best.1.clone();
            for _ in 0..1 + rng.below(4) { v[rng.below(self.nv)] = rng.below(self.a) as u8; }
            let f = self.descend(&mut v);
            if f > best.0 + 1e-6 { best = (f, v); stale = 0; } else { stale += 1; }
        }
        best
    }
}

fn main() {
    let mut s = String::new();
    std::io::stdin().read_to_string(&mut s).unwrap();
    let mut it = s.split_ascii_whitespace();
    let mut int = || it.next().unwrap().parse::<f64>().unwrap();
    let (a, nv, ntype, ntok) = (int() as usize, int() as usize, int() as usize, int() as usize);
    let (lambda, restarts, moves, width, btok, seed, truth) = (int(), int() as usize, int() as usize, int() as usize, int() as usize, int() as u64, int() as usize);
    let mut vec = |n: usize| (0..n).map(|_| int()).collect::<Vec<f64>>();
    let (lp3, lp2, lp1, _) = (vec(a * a * a), vec(a * a), vec(a), vec(a));
    let types: Vec<Vec<(usize, usize)>> = (0..ntype).map(|_| { let k = int() as usize; (0..k).map(|_| (int() as usize, int() as usize)).collect() }).collect();
    let toks: Vec<usize> = (0..ntok).map(|_| int() as usize).collect();
    let tv: Vec<u8> = (0..if truth == 1 { nv } else { 0 }).map(|_| int() as u8).collect();
    let mut cnt = vec![0; ntype];
    for &t in &toks { cnt[t] += 1; }
    let mut aff = vec![vec![]; nv];
    for (t, ty) in types.iter().enumerate() { for &(g, c) in ty { aff[g].push((t, c)); } }
    let p = P { a, nv, lambda, lp3, lp2, lp1, types, toks, cnt, aff };
    let show = |name: &str, f: f64, v: &[u8]| {
        let (l, _) = p.state(v);
        println!("{} {} {} {}", name, f, p.tri(&l) / (ntok - 2) as f64, v.iter().map(|x| x.to_string()).collect::<Vec<_>>().join(" "));
    };
    if truth == 1 { let (l, h) = p.state(&tv); show("truth", p.fit(&l, &h), &tv); }
    let (f, v) = p.beam(width, btok, &tv);
    show("beam", f, &v);
    if restarts > 0 {
        let mut rng = Rng(seed * 2654435761 + 88172645463325252);
        let (f, v) = p.anneal(restarts, moves, &mut rng);
        show("anneal", f, &v);
    }
}
