//! Homophonic substitution solver by simulated annealing, a port of `solve()` in scripts/t347_design_sweep.py.
//! Letter at i = (K[toks[i]] + S[prev[i] + 1]) mod A; S stays 0 unless autokey.
//! Score = letter n-gram log-probability minus LAMBDA x sum over letters of m ln(m / (tot q)).
//!
//! stdin, whitespace separated:
//!   mode(solve|score) A lambda moves restarts seed autokey t0 t1 srate order lpfile n   (srate: share of moves that change a shift)
//!   freq[A] toks[n] prev[n] ngroups {w ids[w]}[ngroups] pairfreq[A*A] grate nfix {id letter}[nfix]; lpfile holds A^order little-endian f64, the oldest letter most significant
//!   score mode only: nt K[nt] ng S[ng]
//!   optional, last: nsides side[nsides], the side of each type id (missing ids are side 0). Letter shares are then held to the
//!   language's shares on each side separately, as for the row and column parts of a square table.
//! A group is the 1 or 2 type ids one cipher token stands for (a letter, or a letter pair). Pair groups also get moves that
//! replace the whole pair with one drawn from pairfreq, a share grate of all moves; with no pair groups the search is as before.
//! Fixed ids (a crib) keep their letter and are never moved.
//! A negative id is an unknown letter: -1 a unit seen too rarely, -2 a unit the caller doubts. It gets no letter, counts as
//! nothing in the letter shares, and adds no letter-model term; the next term is the first full window after it.
//!   solve mode, optional, after the sides: lattice rate ntypes {ncand {len id[len]}[ncand]}[ntypes] nwords type[nwords]
//! With a lattice, each word token is one of its word type's candidate splits (runs of type ids), starting at candidate 0, whose
//! concatenation over the words is toks. A share rate of the moves puts one word type on another candidate, and the score gains
//! sum over type ids of n ln(n / M), n the id's tokens and M the known letters. Ids in a type with 2+ candidates must be known.
//! After the lattice, optional in any order: `joint JRATE` (a share of moves re-splits a word type and, in the same proposal,
//! draws fresh letters for the units the new split brings in, accepted or rejected together) and `temper R SWAP SPACING` (R
//! replica exchange: geometry spaced temperatures, cold replica 0 anneals as usual and is the one reported, swap each SWAP moves).
//! `objective NAME`, lattice only, changes what is maximized and prints "objective NAME VALUE" of the returned state on stderr:
//!   current  as above;
//!   llr      each scored window also loses ln q(c), c its last letter and q the shares the share penalty uses;
//!   chan     n ln(n / M) becomes n ln(n / m), m the tokens of the id's letter;
//!   both     llr and chan.
//! stdout, solve: "per_trigram score" / K / S, then the candidate of each word type if any has 2+; score: "trigram_sum score".

use std::io::{self, Read, Write};

struct Rng(u64);

impl Rng {
    fn next(&mut self) -> u64 {
        self.0 = self.0.wrapping_add(0x9E37_79B9_7F4A_7C15);
        let mut z = self.0;
        z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
        z ^ (z >> 31)
    }
    fn unit(&mut self) -> f64 {
        (self.next() >> 11) as f64 / (1u64 << 53) as f64
    }
    fn below(&mut self, n: usize) -> usize {
        (((self.next() >> 32) * n as u64) >> 32) as usize
    }
}

struct Problem {
    a: usize,
    order: usize,
    lambda: f64,
    lp: Vec<f64>,
    q: Vec<f64>,
    toks: Vec<i64>,
    prev: Vec<i64>,
    autokey: bool,
    nt: usize,
    ng: usize,
    ok: Vec<bool>,
    nsc: f64,
    cnt: Vec<i64>,
    side: Vec<usize>,
    ns: usize,
    stot: Vec<f64>,
    chan: bool,
}

fn nln(n: i64) -> f64 {
    if n > 0 { n as f64 * (n as f64).ln() } else { 0.0 }
}

impl Problem {
    fn tri(&self, l: &[usize], i: usize) -> f64 {
        if self.ok[i] { self.lp[l[i + 1 - self.order..=i].iter().fold(0, |acc, &x| acc * self.a + x)] } else { 0.0 }
    }
    fn kl(&self, m: i64, b: usize) -> f64 {
        if m > 0 { let m = m as f64; m * (m / (self.stot[b / self.a] * self.q[b % self.a])).ln() } else { 0.0 }
    }
    /// Letter-model index of the window ending at slot j, or None where the slot is empty or the window is not all known letters.
    fn window(&self, unit: &[i64], k: &[usize], j: usize) -> Option<usize> {
        if unit[j] == EMPTY { return None; }
        let (mut x, mut w, mut got) = (0, 1, 0);
        for &u in unit[..=j].iter().rev() {
            if u == EMPTY { continue; }
            if u < 0 { return None; }
            x += k[u as usize] * w;
            w *= self.a;
            got += 1;
            if got == self.order { return Some(x); }
        }
        None
    }
    fn base(&self, i: usize) -> usize {
        self.side[self.toks[i] as usize] * self.a
    }
    fn letters(&self, k: &[usize], s: &[usize]) -> Vec<usize> {
        self.toks.iter().zip(&self.prev)
            .map(|(&t, &p)| if t >= 0 { (k[t as usize] + s[(p + 1) as usize]) % self.a } else { 0 })
            .collect()
    }
    fn mass(&self, l: &[usize]) -> Vec<i64> {
        let mut m = vec![0i64; self.ns * self.a];
        for (i, &t) in self.toks.iter().enumerate() {
            if t >= 0 { m[self.base(i) + l[i]] += 1; }
        }
        m
    }
    fn score(&self, l: &[usize], mass: &[i64]) -> (f64, f64) {
        let ts: f64 = (0..l.len()).map(|i| self.tri(l, i)).sum();
        let k: f64 = (0..self.ns * self.a).map(|b| self.kl(mass[b], b)).sum();
        (ts, ts - self.lambda * k)
    }
}

const EMPTY: i64 = i64::MIN;

struct Lattice {
    rate: f64,
    jrate: f64,
    cands: Vec<Vec<Vec<i64>>>,
    words: Vec<usize>,
}

/// The stream's fixed layout: each word token owns as many slots as its type's longest candidate.
struct Slots {
    start: Vec<usize>,
    wt: Vec<usize>,
    of: Vec<Vec<usize>>,
    open: Vec<usize>,
}

impl Slots {
    fn new(lat: &Lattice) -> Slots {
        let (mut start, mut wt, mut of) = (vec![0], Vec::new(), vec![Vec::new(); lat.cands.len()]);
        for (i, &w) in lat.words.iter().enumerate() {
            of[w].push(i);
            wt.extend(std::iter::repeat(w).take(lat.cands[w].iter().map(Vec::len).max().unwrap()));
            start.push(wt.len());
        }
        let open = (0..lat.cands.len()).filter(|&w| lat.cands[w].len() > 1 && !of[w].is_empty()).collect();
        Slots { start, wt, of, open }
    }
    fn write(&self, unit: &mut [i64], w: usize, cand: &[i64]) {
        for &t in &self.of[w] {
            for (i, slot) in unit[self.start[t]..self.start[t + 1]].iter_mut().enumerate() { *slot = cand.get(i).copied().unwrap_or(EMPTY); }
        }
    }
}

fn affected(idx: &[usize], n: usize, order: usize) -> Vec<usize> {
    let mut v: Vec<usize> = idx.iter().flat_map(|&i| (0..order).map(move |d| i + d)).filter(|&j| j < n).collect();
    v.sort_unstable();
    v.dedup();
    v
}

#[allow(clippy::too_many_arguments)]
fn solve(p: &Problem, groups: &[Vec<usize>], pf: &[f64], grate: f64, fixed: &[Option<usize>], moves: usize, restarts: usize, rng: &mut Rng, t0: f64, t1: f64, srate: f64, lat: Option<&Lattice>, temper: Option<(usize, usize, f64)>) -> (f64, Vec<usize>, Vec<usize>, Vec<u8>, f64) {
    let (a, n) = (p.a, p.toks.len());
    let mut occ = vec![Vec::new(); p.nt];
    let mut gocc = vec![Vec::new(); p.ng];
    for (i, &t) in p.toks.iter().enumerate() {
        if t >= 0 { occ[t as usize].push(i); gocc[(p.prev[i] + 1) as usize].push(i); }
    }
    let taff: Vec<Vec<usize>> = occ.iter().map(|o| affected(o, n, p.order)).collect();
    let gaff: Vec<Vec<usize>> = if p.autokey { gocc.iter().map(|o| affected(o, n, p.order)).collect() } else { Vec::new() };
    let types: Vec<usize> = (0..p.nt).filter(|&t| p.cnt[t] > 0 && fixed[t].is_none()).collect();
    let gl: Vec<usize> = if p.autokey { (1..p.ng).filter(|&g| !gocc[g].is_empty()).collect() } else { Vec::new() };
    let mut order: Vec<usize> = (0..groups.len()).collect();
    order.sort_by_key(|&g| std::cmp::Reverse(p.cnt[groups[g][0]]));
    let pg: Vec<usize> = if p.autokey { Vec::new() } else { (0..groups.len()).filter(|&g| groups[g].len() == 2 && p.cnt[groups[g][0]] > 0 && groups[g].iter().all(|&v| fixed[v].is_none())).collect() };
    let paff: Vec<Vec<usize>> = groups.iter().map(|g| if g.len() == 2 { let mut o = occ[g[0]].clone(); o.extend(&occ[g[1]]); affected(&o, n, p.order) } else { Vec::new() }).collect();
    let pw: Vec<usize> = (0..p.order).map(|d| a.pow(d as u32)).collect();
    let weight = |t: usize, j: usize| -> u32 { (j + 1 - p.order..=j).filter(|&i| p.toks[i] == t as i64).map(|i| pw[j - i]).sum::<usize>() as u32 };
    let (mut toff, mut tj, mut tw) = (vec![0usize; p.nt + 1], Vec::new(), Vec::new());
    if !p.autokey {
        for t in 0..p.nt {
            for &j in &taff[t] { if p.ok[j] { tj.push(j as u32); tw.push(weight(t, j)); } }
            toff[t + 1] = tj.len();
        }
    }
    let (mut poff, mut pj, mut pw0, mut pw1) = (vec![0usize; groups.len() + 1], Vec::new(), Vec::new(), Vec::new());
    for gi in 0..groups.len() {
        if !p.autokey && groups[gi].len() == 2 && groups[gi][0] != groups[gi][1] {
            for &j in &paff[gi] { if p.ok[j] { pj.push(j as u32); pw0.push(weight(groups[gi][0], j)); pw1.push(weight(groups[gi][1], j)); } }
        }
        poff[gi + 1] = pj.len();
    }
    let wmax = (0..p.nt).map(|t| toff[t + 1] - toff[t]).chain((0..groups.len()).map(|g| poff[g + 1] - poff[g])).max().unwrap_or(0);
    let (mut nv, mut ni) = (vec![0f64; wmax], vec![0u32; wmax]);
    let den: Vec<f64> = (0..a * p.ns).map(|b| p.stot[b / a] * p.q[b % a]).collect();
    let klf = |m: i64, b: usize| -> f64 { if m > 0 { let m = m as f64; m * (m / den[b]).ln() } else { 0.0 } };
    let fast = !p.autokey && groups.iter().all(|g| g.len() == 1 || g[0] != g[1]);
    let mut cum = Vec::with_capacity(a * a);
    let mut acc = 0.0;
    for &x in pf { acc += x; cum.push(acc); }
    let ptot: f64 = pg.iter().map(|&g| p.cnt[groups[g][0]] as f64).sum::<f64>().max(1.0);
    let cool = (t1 / t0).powf(1.0 / moves.max(1) as f64);
    let slots = lat.map(Slots::new);
    let (mut best, mut bestc, mut bestn) = ((f64::NEG_INFINITY, Vec::new(), Vec::new(), 0.0), Vec::new(), p.nsc);
    let na_ = a * p.ns;
    let mut delta = vec![0i64; na_];
    let noise: f64 = std::env::var("VOYNICH_INIT_NOISE").ok().and_then(|v| v.parse().ok()).unwrap_or(1e-3);
    for _ in 0..restarts {
        let mut k = vec![0usize; p.nt];
        let mut s = vec![0usize; p.ng];
        let mut mass = vec![0i64; na_];
        let mut pmass = vec![0f64; a * a];
        for &gi in &order {
            let g = &groups[gi];
            if g.iter().any(|&v| fixed[v].is_some()) {
                for &v in g {
                    let c = fixed[v].unwrap_or(0);
                    k[v] = c;
                    mass[p.side[v] * a + c] += p.cnt[v];
                }
                if g.len() == 2 { pmass[k[g[0]] * a + k[g[1]]] += p.cnt[g[0]] as f64; }
            } else if g.len() == 1 {
                let t = g[0];
                let sb0 = p.side[t] * a;
                let mut bc = 0;
                let mut bv = f64::NEG_INFINITY;
                for c in 0..a {
                    let v = p.q[c] - mass[sb0 + c] as f64 / p.stot[p.side[t]] + rng.unit() * noise;
                    if v > bv { bv = v; bc = c; }
                }
                k[t] = bc;
                mass[sb0 + bc] += p.cnt[t];
            } else {
                let w = p.cnt[g[0]];
                let mut bc = 0;
                let mut bv = f64::NEG_INFINITY;
                for x in 0..a * a {
                    let v = pf[x] / acc - pmass[x] / ptot + rng.unit() * 1e-6;
                    if v > bv { bv = v; bc = x; }
                }
                pmass[bc] += w as f64;
                k[g[0]] = bc / a;
                k[g[1]] = bc % a;
                mass[p.side[g[0]] * a + bc / a] += w;
                mass[p.side[g[1]] * a + bc % a] += p.cnt[g[1]];
            }
        }
        if p.autokey {
            for g in 1..p.ng { s[g] = rng.below(a); }
        }
        let mut l = p.letters(&k, &s);
        if p.autokey { mass = p.mass(&l); }
        let (mut ts, mut score) = p.score(&l, &mass);
        if p.chan { score += p.cnt.iter().map(|&c| nln(c)).sum::<f64>() - mass.iter().map(|&m| nln(m)).sum::<f64>(); }
        let (mut sb, mut kb, mut sbb, mut tb) = (score, k.clone(), s.clone(), ts);
        let mut temp = t0;
        let (mut cb, mut nb) = (Vec::new(), p.nsc);
        if let (Some(lat), Some(sl)) = (lat, &slots) {
            let ns = sl.wt.len();
            let (nrep, swapev, spacing) = temper.unwrap_or((1, 0, 1.0));
            struct Rep {
                k: Vec<usize>, choice: Vec<u8>, unit: Vec<i64>, occ: Vec<Vec<u32>>,
                ix: Vec<u32>, tv: Vec<f64>, ok: Vec<bool>, mass: Vec<i64>,
                stot: f64, dens: Vec<f64>, klv: Vec<f64>, score: f64, ts: f64, nok: i64,
            }
            let lk = |m: i64, d: f64| -> f64 { if m > 0 { let m = m as f64; m * (m / d).ln() } else { 0.0 } };
            let mut reps: Vec<Rep> = (0..nrep).map(|_| {
                let choice = vec![0u8; lat.cands.len()];
                let mut unit = vec![EMPTY; ns];
                for w in 0..lat.cands.len() { sl.write(&mut unit, w, &lat.cands[w][0]); }
                let mut occ: Vec<Vec<u32>> = vec![Vec::new(); p.nt];
                for (j, &u) in unit.iter().enumerate() { if u >= 0 { occ[u as usize].push(j as u32); } }
                let (mut ix, mut tv, mut ok) = (vec![0u32; ns], vec![0f64; ns], vec![false; ns]);
                let mut nok = 0i64;
                for j in 0..ns {
                    if let Some(x) = p.window(&unit, &k, j) { ix[j] = x as u32; tv[j] = p.lp[x]; ok[j] = true; nok += 1; }
                }
                let stot = p.stot[0];
                let dens = den.clone();
                let klv: Vec<f64> = (0..a).map(|x| lk(mass[x], dens[x])).collect();
                Rep { k: k.clone(), choice, unit, occ, ix, tv, ok, mass: mass.clone(), stot, dens, klv, score, ts, nok }
            }).collect();
            let mut temps: Vec<f64> = (0..nrep).map(|i| if i == 0 { t0 } else { t0 * spacing.powi(i as i32) }).collect();
            let cool0 = (t1 / t0).powf(1.0 / moves.max(1) as f64);
            let mut dix = vec![0i64; ns];
            let mut seen = vec![false; ns];
            let (mut touched, mut saved, mut newv, mut dn) = (Vec::<usize>::new(), Vec::<(u32, f64, bool)>::new(), Vec::<(u32, f64)>::new(), Vec::<(usize, i64)>::new());
            let mut m2: Vec<i64> = Vec::new();
            let mut parity = 0;
            for _mi in 0..moves {
                for r in 0..nrep {
                    let rep = &mut reps[r];
                    let cur = temps[r];
                    if r == 0 { temps[0] *= cool0; }
                    touched.clear();
                    let mut next = 0;
                    let mut joint = false;
                    let (mut jtot, mut jtt) = (0.0f64, 0.0f64);
                    let (mut jw, mut jc, mut jwas) = (0usize, 0usize, 0usize);
                    let (mut jk, mut jtouch, mut kmass, mut kklv) = (Vec::<(usize, usize)>::new(), Vec::<(usize, u32, f64)>::new(), Vec::<i64>::new(), Vec::<f64>::new());
                    if lat.jrate > 0.0 && !sl.open.is_empty() && rng.unit() < lat.jrate {
                        // Joint move: fresh letters on the units a new split brings in, then that same split,
                        // accepted or rejected together so a right re-split need not wait for its letters.
                        joint = true;
                        jk.clear(); jtouch.clear(); jtot = 0.0; jtt = 0.0;
                        jw = sl.open[rng.below(sl.open.len())];
                        jwas = rep.choice[jw] as usize;
                        let mut cc = rng.below(lat.cands[jw].len() - 1);
                        if cc >= jwas { cc += 1; }
                        jc = cc;
                        let (from, to) = (&lat.cands[jw][jwas], &lat.cands[jw][jc]);
                        kmass = rep.mass.clone();
                        kklv = rep.klv.clone();
                        for &uu in to {
                            let u = uu as usize;
                            if from.contains(&uu) || fixed[u].is_some() { continue; }
                            let cnew = rng.below(a);
                            let kold = rep.k[u];
                            if cnew == kold { continue; }
                            let dkey = cnew as i64 - kold as i64;
                            let (mut jjj, mut jtouched) = (0usize, Vec::<usize>::new());
                            for &i in &rep.occ[u] {
                                let (mut j, mut d) = (i as usize, 0);
                                while d < p.order && j < ns {
                                    if rep.unit[j] != EMPTY {
                                        if rep.ok[j] {
                                            dix[j] += dkey * pw[d] as i64;
                                            if !seen[j] { seen[j] = true; jtouch.push((j, rep.ix[j], rep.tv[j])); }
                                            if j >= jjj { jtouched.push(j); jjj = j + 1; }
                                        }
                                        d += 1;
                                    }
                                    j += 1;
                                }
                            }
                            let (mut old, mut new) = (-0.0f64, -0.0f64);
                            for &j in &jtouched {
                                old += rep.tv[j];
                                let q = (rep.ix[j] as i64 + dix[j]) as usize;
                                dix[j] = 0;
                                let v = p.lp[q];
                                new += v;
                                rep.ix[j] = q as u32;
                                rep.tv[j] = v;
                            }
                            let cnt = rep.occ[u].len() as i64;
                            let (x0, x1) = if kold < cnew { (kold, cnew) } else { (cnew, kold) };
                            let (e0, e1) = if kold < cnew { (-cnt, cnt) } else { (cnt, -cnt) };
                            let (k0, k1) = (lk(rep.mass[x0] + e0, rep.dens[x0]), lk(rep.mass[x1] + e1, rep.dens[x1]));
                            jtot += (new - old) - p.lambda * ((k0 - rep.klv[x0]) + (k1 - rep.klv[x1]));
                            jtt += new - old;
                            if p.chan { jtot -= (nln(rep.mass[x0] + e0) - nln(rep.mass[x0])) + (nln(rep.mass[x1] + e1) - nln(rep.mass[x1])); }
                            rep.mass[x0] += e0;
                            rep.mass[x1] += e1;
                            rep.klv[x0] = k0;
                            rep.klv[x1] = k1;
                            rep.k[u] = cnew;
                            jk.push((u, kold));
                        }
                    }
                    if !sl.open.is_empty() && (joint || rng.unit() < lat.rate) {
                        let w = if joint { jw } else { sl.open[rng.below(sl.open.len())] };
                        let was = if joint { jwas } else { rep.choice[w] as usize };
                        let c = if joint { jc } else { let d = rng.below(lat.cands[w].len() - 1); if d >= was { d + 1 } else { d } };
                        let f = sl.of[w].len() as i64;
                        for &t in &sl.of[w] {
                            let (mut j, end, mut after) = (sl.start[t], sl.start[t + 1], 0);
                            while j < ns && (j < end || after + 1 < p.order) {
                                if j >= end && rep.unit[j] != EMPTY && sl.wt[j] != w { after += 1; }
                                if j >= next { touched.push(j); next = j + 1; }
                                j += 1;
                            }
                        }
                        saved.clear();
                        saved.extend(touched.iter().map(|&j| (rep.ix[j], rep.tv[j], rep.ok[j])));
                        let mut old = -0.0f64;
                        for &j in &touched { old += rep.tv[j]; }
                        sl.write(&mut rep.unit, w, &lat.cands[w][c]);
                        let (mut new, mut dok) = (-0.0f64, 0i64);
                        for &j in &touched {
                            dok -= rep.ok[j] as i64;
                            match p.window(&rep.unit, &rep.k, j) {
                                Some(x) => { rep.ix[j] = x as u32; rep.tv[j] = p.lp[x]; rep.ok[j] = true; dok += 1; }
                                None => { rep.tv[j] = 0.0; rep.ok[j] = false; }
                            }
                            new += rep.tv[j];
                        }
                        m2.clone_from(&rep.mass);
                        dn.clear();
                        let (from, to) = (&lat.cands[w][was], &lat.cands[w][c]);
                        for (cand, sign) in [(from, -f), (to, f)] {
                            for &u in cand {
                                let u = u as usize;
                                m2[rep.k[u]] += sign;
                                match dn.iter_mut().find(|x| x.0 == u) { Some(x) => x.1 += sign, None => dn.push((u, sign)) }
                            }
                        }
                        let stot2 = rep.stot + (f * (to.len() as i64 - from.len() as i64)) as f64;
                        let k_old: f64 = rep.klv.iter().sum();
                        let k_new: f64 = (0..a).map(|x| lk(m2[x], stot2 * p.q[x])).sum();
                        let du: f64 = dn.iter().map(|&(u, d)| nln(rep.occ[u].len() as i64 + d) - nln(rep.occ[u].len() as i64)).sum::<f64>()
                            - if p.chan { (0..a).map(|x| nln(m2[x]) - nln(rep.mass[x])).sum::<f64>() } else { stot2 * stot2.ln() - rep.stot * rep.stot.ln() };
                        let dt = new - old;
                        let d = dt - p.lambda * (k_new - k_old) + du;
                        let dv = if joint { d + jtot } else { d };
                        if dv >= 0.0 || rng.unit() < (dv / cur).exp() {
                            rep.mass = m2.clone();
                            rep.stot = stot2;
                            for x in 0..a { rep.dens[x] = rep.stot * p.q[x]; rep.klv[x] = lk(rep.mass[x], rep.dens[x]); }
                            for &(u, _) in &dn {
                                rep.occ[u].retain(|&j| sl.wt[j as usize] != w);
                                for &t in &sl.of[w] {
                                    for j in sl.start[t]..sl.start[t + 1] { if rep.unit[j] == u as i64 { rep.occ[u].push(j as u32); } }
                                }
                                rep.occ[u].sort();
                            }
                            rep.choice[w] = c as u8;
                            rep.nok += dok;
                            rep.score += dv;
                            rep.ts += dt + if joint { jtt } else { 0.0 };
                        } else {
                            sl.write(&mut rep.unit, w, &lat.cands[w][was]);
                            for (&j, &(x, v, o)) in touched.iter().zip(&saved) { rep.ix[j] = x; rep.tv[j] = v; rep.ok[j] = o; }
                            if joint {
                                for &(j, x, v) in &jtouch { rep.ix[j] = x; rep.tv[j] = v; }
                                for &(u, kold) in &jk { rep.k[u] = kold; }
                                rep.mass.clone_from(&kmass);
                                rep.klv.clone_from(&kklv);
                            }
                        }
                        for &(j, _, _) in &jtouch { seen[j] = false; } // jtouch is rebuilt each move, so clear the flags now while it still lists this move's slots
                    } else {
                        let t = types[rng.below(types.len())];
                        let c = rng.below(a);
                        if c == rep.k[t] { continue; }
                        let dkey = c as i64 - rep.k[t] as i64;
                        for &i in &rep.occ[t] {
                            let (mut j, mut d) = (i as usize, 0);
                            while d < p.order && j < ns {
                                if rep.unit[j] != EMPTY {
                                    if rep.ok[j] {
                                        dix[j] += dkey * pw[d] as i64;
                                        if j >= next { touched.push(j); next = j + 1; }
                                    }
                                    d += 1;
                                }
                                j += 1;
                            }
                        }
                        newv.clear();
                        let mut old = -0.0f64;
                        let mut new = -0.0f64;
                        for &j in &touched {
                            old += rep.tv[j];
                            let q = (rep.ix[j] as i64 + dix[j]) as usize;
                            dix[j] = 0;
                            let v = p.lp[q];
                            new += v;
                            newv.push((q as u32, v));
                        }
                        let dt = new - old;
                        let cnt = rep.occ[t].len() as i64;
                        let (x0, x1) = if rep.k[t] < c { (rep.k[t], c) } else { (c, rep.k[t]) };
                        let (e0, e1) = if rep.k[t] < c { (-cnt, cnt) } else { (cnt, -cnt) };
                        let (k0, k1) = (lk(rep.mass[x0] + e0, rep.dens[x0]), lk(rep.mass[x1] + e1, rep.dens[x1]));
                        let mut dk = 0.0;
                        dk += k0 - rep.klv[x0];
                        dk += k1 - rep.klv[x1];
                        let mut d = dt - p.lambda * dk;
                        if p.chan { d -= (nln(rep.mass[x0] + e0) - nln(rep.mass[x0])) + (nln(rep.mass[x1] + e1) - nln(rep.mass[x1])); }
                        if d >= 0.0 || rng.unit() < (d / cur).exp() {
                            rep.mass[x0] += e0;
                            rep.mass[x1] += e1;
                            rep.klv[x0] = k0;
                            rep.klv[x1] = k1;
                            for (&j, &(x, v)) in touched.iter().zip(&newv) { rep.ix[j] = x; rep.tv[j] = v; }
                            rep.k[t] = c;
                            rep.score += d;
                            rep.ts += dt;
                        }
                    }
                    if r == 0 && rep.score > sb { sb = rep.score; kb.clone_from(&rep.k); sbb.clone_from(&s); cb.clone_from(&rep.choice); tb = rep.ts; nb = rep.nok.max(1) as f64; }
                }
                if nrep > 1 && swapev > 0 && (_mi + 1) % swapev == 0 {
                    for i in (parity..nrep - 1).step_by(2) {
                        let df = (1.0 / temps[i + 1] - 1.0 / temps[i]) * (reps[i].score - reps[i + 1].score);
                        if df >= 0.0 || rng.unit() < df.exp() { reps.swap(i, i + 1); }
                    }
                    parity ^= 1;
                }
            }
            if cb.is_empty() { cb = vec![0u8; lat.cands.len()]; }
        } else if fast {  // no autokey: a type's occurrences share one letter, so a move adds dkey x a fixed weight to each window's index
            let mut tv = vec![0f64; n];
            let mut ix = vec![0u32; n];
            for j in 0..n { if p.ok[j] { let x = l[j + 1 - p.order..=j].iter().fold(0, |acc, &x| acc * a + x); ix[j] = x as u32; tv[j] = p.lp[x]; } }
            let mut klv: Vec<f64> = (0..na_).map(|x| klf(mass[x], x)).collect();
            for _ in 0..moves {
                let cur = temp;
                temp *= cool;
                if !pg.is_empty() && rng.unit() < grate {
                    let gi = pg[rng.below(pg.len())];
                    let (v0, v1) = (groups[gi][0], groups[gi][1]);
                    let r = rng.unit() * acc;
                    let x = cum.partition_point(|&c| c <= r).min(a * a - 1);
                    let (na, nb) = (x / a, x % a);
                    if na == k[v0] && nb == k[v1] { continue; }
                    let (d0, d1) = (na as i64 - k[v0] as i64, nb as i64 - k[v1] as i64);
                    let (lo, hi) = (poff[gi], poff[gi + 1]);
                    let mut old = -0.0f64;
                    let mut new = -0.0f64;
                    for m in lo..hi {
                        let j = pj[m] as usize;
                        old += tv[j];
                        let q = (ix[j] as i64 + d0 * pw0[m] as i64 + d1 * pw1[m] as i64) as usize;
                        let v = p.lp[q];
                        new += v;
                        nv[m - lo] = v;
                        ni[m - lo] = q as u32;
                    }
                    let dt = new - old;
                    let (b0, b1) = (p.side[v0] * a, p.side[v1] * a);
                    delta[b0 + k[v0]] -= p.cnt[v0]; delta[b0 + na] += p.cnt[v0];
                    delta[b1 + k[v1]] -= p.cnt[v1]; delta[b1 + nb] += p.cnt[v1];
                    let mut dk = 0.0;
                    for x in 0..na_ {
                        if delta[x] != 0 { dk += p.kl(mass[x] + delta[x], x) - p.kl(mass[x], x); }
                    }
                    let d = dt - p.lambda * dk;
                    if d >= 0.0 || rng.unit() < (d / cur).exp() {
                        for x in 0..na_ { if delta[x] != 0 { mass[x] += delta[x]; klv[x] = klf(mass[x], x); } }
                        for m in lo..hi { let j = pj[m] as usize; tv[j] = nv[m - lo]; ix[j] = ni[m - lo]; }
                        k[v0] = na;
                        k[v1] = nb;
                        score += d;
                        ts += dt;
                    }
                    delta.iter_mut().for_each(|x| *x = 0);
                    if score > sb { sb = score; kb.clone_from(&k); sbb.clone_from(&s); tb = ts; }
                    continue;
                }
                let t = types[rng.below(types.len())];
                let c = rng.below(a);
                if c == k[t] { continue; }
                let dkey = c as i64 - k[t] as i64;
                let (lo, hi) = (toff[t], toff[t + 1]);
                let mut old = -0.0f64;
                let mut new = -0.0f64;
                for m in lo..hi {
                    let j = tj[m] as usize;
                    let q = (ix[j] as i64 + dkey * tw[m] as i64) as usize;
                    debug_assert!(j < n && q < p.lp.len() && m - lo < wmax);
                    // SAFETY: tj holds positions below n, a window index stays below a^order, and no type has more than wmax windows
                    unsafe {
                        old += *tv.get_unchecked(j);
                        let v = *p.lp.get_unchecked(q);
                        new += v;
                        *nv.get_unchecked_mut(m - lo) = v;
                        *ni.get_unchecked_mut(m - lo) = q as u32;
                    }
                }
                let dt = new - old;
                let b = p.side[t] * a;
                let (x0, x1) = if k[t] < c { (b + k[t], b + c) } else { (b + c, b + k[t]) };
                let (e0, e1) = if k[t] < c { (-p.cnt[t], p.cnt[t]) } else { (p.cnt[t], -p.cnt[t]) };
                let (k0, k1) = (klf(mass[x0] + e0, x0), klf(mass[x1] + e1, x1));
                let mut dk = 0.0;
                dk += k0 - klv[x0];
                dk += k1 - klv[x1];
                let d = dt - p.lambda * dk;
                if d >= 0.0 || rng.unit() < (d / cur).exp() {
                    mass[x0] += e0;
                    mass[x1] += e1;
                    klv[x0] = k0;
                    klv[x1] = k1;
                    for m in lo..hi { let j = tj[m] as usize; tv[j] = nv[m - lo]; ix[j] = ni[m - lo]; }
                    k[t] = c;
                    score += d;
                    ts += dt;
                }
                if score > sb { sb = score; kb.clone_from(&k); sbb.clone_from(&s); tb = ts; }
            }
        } else {
            for _ in 0..moves {
                let cur = temp;
                temp *= cool;
                if !pg.is_empty() && rng.unit() < grate {
                    let gi = pg[rng.below(pg.len())];
                    let (v0, v1) = (groups[gi][0], groups[gi][1]);
                    let r = rng.unit() * acc;
                    let x = cum.partition_point(|&c| c <= r).min(a * a - 1);
                    let (na, nb) = (x / a, x % a);
                    if na == k[v0] && nb == k[v1] { continue; }
                    let js = &paff[gi];
                    let old: f64 = js.iter().map(|&j| p.tri(&l, j)).sum();
                    let (b0, b1) = (p.side[v0] * a, p.side[v1] * a);
                    for &i in &occ[v0] { delta[b0 + l[i]] -= 1; delta[b0 + na] += 1; l[i] = na; }
                    for &i in &occ[v1] { delta[b1 + l[i]] -= 1; delta[b1 + nb] += 1; l[i] = nb; }
                    let dt = js.iter().map(|&j| p.tri(&l, j)).sum::<f64>() - old;
                    let mut dk = 0.0;
                    for x in 0..na_ {
                        if delta[x] != 0 { dk += p.kl(mass[x] + delta[x], x) - p.kl(mass[x], x); }
                    }
                    let d = dt - p.lambda * dk;
                    if d >= 0.0 || rng.unit() < (d / cur).exp() {
                        for x in 0..na_ { mass[x] += delta[x]; }
                        k[v0] = na;
                        k[v1] = nb;
                        score += d;
                        ts += dt;
                    } else {
                        for &i in &occ[v0] { l[i] = k[v0]; }
                        for &i in &occ[v1] { l[i] = k[v1]; }
                    }
                    delta.iter_mut().for_each(|x| *x = 0);
                    if score > sb { sb = score; kb.clone_from(&k); sbb.clone_from(&s); tb = ts; }
                    continue;
                }
                let s_move = !gl.is_empty() && rng.unit() < srate;
                let (idx, js, slot, c, dkey) = if s_move {
                    let g = gl[rng.below(gl.len())];
                    let c = rng.below(a);
                    if c == s[g] { continue; }
                    (&gocc[g], &gaff[g], g, c, c as i64 - s[g] as i64)
                } else {
                    let t = types[rng.below(types.len())];
                    let c = rng.below(a);
                    if c == k[t] { continue; }
                    (&occ[t], &taff[t], t, c, c as i64 - k[t] as i64)
                };
                let old: f64 = js.iter().map(|&j| p.tri(&l, j)).sum();
                for &i in idx {
                    let from = l[i];
                    let to = (from as i64 + dkey).rem_euclid(a as i64) as usize;
                    let b = p.base(i);
                    delta[b + from] -= 1;
                    delta[b + to] += 1;
                    l[i] = to;
                }
                let dt = js.iter().map(|&j| p.tri(&l, j)).sum::<f64>() - old;
                let mut dk = 0.0;
                for x in 0..na_ {
                    if delta[x] != 0 { dk += p.kl(mass[x] + delta[x], x) - p.kl(mass[x], x); }
                }
                let d = dt - p.lambda * dk;
                if d >= 0.0 || rng.unit() < (d / cur).exp() {
                    for x in 0..na_ { mass[x] += delta[x]; }
                    if s_move { s[slot] = c; } else { k[slot] = c; }
                    score += d;
                    ts += dt;
                } else {
                    for &i in idx { l[i] = (l[i] as i64 - dkey).rem_euclid(a as i64) as usize; }
                }
                delta.iter_mut().for_each(|x| *x = 0);
                if score > sb { sb = score; kb.clone_from(&k); sbb.clone_from(&s); tb = ts; }
            }
        }
        if sb > best.0 { best = (sb, kb, sbb, tb); bestc = cb; bestn = nb; }
    }
    (best.3 / bestn, best.1, best.2, bestc, best.0)
}

fn main() {
    let mut input = String::new();
    io::stdin().read_to_string(&mut input).expect("read stdin");
    let mut it = input.split_whitespace();
    let mut next = || it.next().unwrap_or("");
    let mode = next().to_string();
    let a: usize = next().parse().unwrap();
    let lambda: f64 = next().parse().unwrap();
    let moves: usize = next().parse().unwrap();
    let restarts: usize = next().parse().unwrap();
    let seed: u64 = next().parse().unwrap();
    let autokey = next() == "1";
    let t0: f64 = next().parse().unwrap();
    let t1: f64 = next().parse().unwrap();
    let srate: f64 = next().parse().unwrap();
    let order: usize = next().parse().unwrap();
    let lpfile = next().to_string();
    let n: usize = next().parse().unwrap();
    let raw = std::fs::read(&lpfile).expect("read lpfile");
    let mut lp: Vec<f64> = raw.chunks_exact(8).map(|b| f64::from_le_bytes(b.try_into().unwrap())).collect();
    assert_eq!(lp.len(), a.pow(order as u32), "lpfile size");
    let q: Vec<f64> = (0..a).map(|_| next().parse::<f64>().unwrap().max(1e-6)).collect();
    let toks: Vec<i64> = (0..n).map(|_| next().parse().unwrap()).collect();
    let prev: Vec<i64> = (0..n).map(|_| next().parse().unwrap()).collect();
    let ngroups: usize = next().parse().unwrap();
    let groups: Vec<Vec<usize>> = (0..ngroups).map(|_| { let w: usize = next().parse().unwrap(); (0..w).map(|_| next().parse().unwrap()).collect() }).collect();
    let pf: Vec<f64> = (0..a * a).map(|_| next().parse().unwrap()).collect();
    let grate: f64 = next().parse().unwrap();
    let nfix: usize = next().parse().unwrap();
    let mut fixed: Vec<Option<usize>> = Vec::new();
    for _ in 0..nfix {
        let v: usize = next().parse().unwrap();
        let c: usize = next().parse().unwrap();
        if fixed.len() <= v { fixed.resize(v + 1, None); }
        fixed[v] = Some(c);
    }
    let nt = toks.iter().copied().max().map_or(0, |m| (m + 1).max(0) as usize);
    let ng = (prev.iter().copied().max().unwrap_or(-1) + 2) as usize;
    let mut cnt = vec![0i64; nt];
    for &t in &toks { if t >= 0 { cnt[t as usize] += 1; } }
    let ok: Vec<bool> = (0..n).map(|i| i + 1 >= order && toks[i + 1 - order..=i].iter().all(|&t| t >= 0)).collect();
    let nsc = ok.iter().filter(|&&b| b).count().max(1) as f64;
    let tot = cnt.iter().sum::<i64>() as f64;
    fixed.resize(nt.max(fixed.len()), None);
    let (mut sk, mut ss) = (Vec::new(), Vec::new());
    if mode == "score" {
        let knt: usize = next().parse().unwrap();
        sk = (0..knt).map(|_| next().parse().unwrap()).collect();
        let kng: usize = next().parse().unwrap();
        ss = (0..kng).map(|_| next().parse().unwrap()).collect();
    }
    let mut tail = next();
    let mut side: Vec<usize> = Vec::new();
    if !tail.is_empty() && tail != "lattice" && tail != "objective" {
        let c: usize = tail.parse().unwrap();
        side = (0..c).map(|_| next().parse().unwrap()).collect();
        tail = next();
    }
    let mut lattice = if tail == "lattice" {
        let rate: f64 = next().parse().unwrap();
        let ntypes: usize = next().parse().unwrap();
        let cands: Vec<Vec<Vec<i64>>> = (0..ntypes).map(|_| {
            let nc: usize = next().parse().unwrap();
            (0..nc).map(|_| { let len: usize = next().parse().unwrap(); (0..len).map(|_| next().parse().unwrap()).collect() }).collect()
        }).collect();
        let nwords: usize = next().parse().unwrap();
        Some(Lattice { rate, jrate: 0.0, cands, words: (0..nwords).map(|_| next().parse().unwrap()).collect() })
    } else {
        assert!(tail != "objective", "objective needs a lattice");
        None
    };
    let mut temper = None;
    let mut objective: Option<&str> = None;
    if lattice.is_some() {
        loop {
            let t = next();
            if t == "temper" {
                let r: usize = next().parse().unwrap();
                let sw: usize = next().parse().unwrap();
                let sp: f64 = next().parse().unwrap();
                temper = Some((r, sw, sp));
            } else if t == "joint" {
                let jr: f64 = next().parse().unwrap();
                lattice.as_mut().unwrap().jrate = jr;
            } else if t == "objective" {
                let name = next();
                assert!(["current", "llr", "chan", "both"].contains(&name), "unknown objective {name:?}");
                objective = Some(name);
            } else {
                break;
            }
        }
    }
    side.resize(nt, 0);
    let ns = side.iter().copied().max().map_or(1, |m| m + 1);
    let mut stot = vec![0f64; ns];
    for t in 0..nt { stot[side[t]] += cnt[t] as f64; }
    if ns == 1 { stot[0] = tot; }
    let chan = matches!(objective, Some("chan" | "both"));
    // The letter model's own table, kept when the scored one is changed.
    let letters_lp = matches!(objective, Some("llr" | "both")).then(|| lp.clone());
    if letters_lp.is_some() {
        for (x, v) in lp.iter_mut().enumerate() { *v -= q[x % a].ln(); }
    }
    let p = Problem { a, order, lambda, lp, q, toks, prev, autokey, nt, ng, ok, nsc, cnt, side, ns, stot, chan };
    let out = io::stdout();
    let mut out = out.lock();
    if mode == "score" {
        let (k, s) = (sk, ss);
        let l = p.letters(&k, &s);
        let (ts, score) = p.score(&l, &p.mass(&l));
        writeln!(out, "{ts:.10} {score:.10}").unwrap();
        return;
    }
    if let Some(lat) = &lattice {
        assert!(!p.autokey && p.ns == 1 && groups.iter().all(|g| g.len() == 1), "a lattice needs single ids, no autokey and no sides");
        assert!(lat.words.iter().flat_map(|&w| lat.cands[w][0].iter()).eq(p.toks.iter()), "candidate 0 of the words must spell toks");
        assert!(lat.cands.iter().filter(|c| c.len() > 1).all(|c| c.len() <= 256 && c.iter().flatten().all(|&u| u >= 0 && (u as usize) < p.nt && p.cnt[u as usize] > 0)), "ids with a choice must be known and in toks");
    }
    let mut rng = Rng(seed);
    let (mut per, k, s, choice, best) = solve(&p, &groups, &pf, grate, &fixed, moves, restarts, &mut rng, t0, t1, srate, lattice.as_ref(), temper);
    if let (Some(lm), Some(lat)) = (&letters_lp, &lattice) {
        let units: Vec<i64> = lat.words.iter().flat_map(|&w| lat.cands[w][choice[w] as usize].iter().copied()).collect();
        let (sum, n) = (0..units.len()).filter_map(|j| p.window(&units, &k, j)).fold((0.0, 0u64), |(sum, n), x| (sum + lm[x], n + 1));
        per = sum / n.max(1) as f64;
    }
    if let Some(name) = objective {
        // The anneal's score leaves out the starting stream's unigram term, except under chan and both.
        let rest = if p.chan { 0.0 } else { p.cnt.iter().map(|&c| nln(c)).sum::<f64>() - nln(p.cnt.iter().sum()) };
        eprintln!("objective {name} {:.10}", best + rest);
    }
    let join = |v: &[usize]| v.iter().map(|x| x.to_string()).collect::<Vec<_>>().join(" ");
    writeln!(out, "{per:.10}\n{}\n{}", join(&k), join(&s)).unwrap();
    if lattice.is_some_and(|l| l.cands.iter().any(|c| c.len() > 1)) {
        writeln!(out, "{}", join(&choice.iter().map(|&c| c as usize).collect::<Vec<_>>())).unwrap();
    }
}
