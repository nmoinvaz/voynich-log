## T386 test 1: a Galen degree slot at the head of herbal pages (IT2a-n.txt)

Window: first 12 words of a paragraph; T = summed excess page hits of the top 16 units over the page's 12-word blocks aligned on that paragraph start (v2; null: a random block per page, 200 draws), per page; z against those draws. D = T(page heads) - max(T other contexts) on 40-page subsets (20 subsets).

| Text | Mode | Pages | T, all pages | z | T, subsets | Top units (excess pages) |
|---|---|---:|---:|---:|---:|---|
| Pliny poured (plain) | core | 127 | 0.651 | 7.1 | 0.954 | ua 14.0, s 8.8, iximu 7.4, ener 6.6 |
| Pliny + formula, plain spelling | core | 127 | 3.609 | 59.9 | 3.734 | rad 90.2, s 83.9, alid 48.6, umid 48.6 |
| Pliny + formula, 3 homophones, ends varied | core | 127 | 3.403 | 71.4 | 3.581 | et1 35.1, in1 34.2, est2 32.6, gradu0 32.5 |
| Latin Bible chunks poured | core | 127 | 0.527 | 2.7 | 0.870 | o 9.1, err 5.8, ua 5.5, ute 5.4 |
| Pliny poured (plain) | whole | 127 | 0.628 | 6.3 | 0.878 | est 9.7, diximus 7.4, quae 7.0, genera 6.5 |
| Pliny + formula, plain spelling | whole | 127 | 4.489 | 61.0 | 4.561 | gradu 90.5, est 84.8, in 62.3, et 50.1 |
| Pliny + formula, 3 homophones, ends varied | whole | 127 | 0.760 | 9.0 | 1.104 | bgradu0n 8.1, din0l 7.8, dest2n 7.2, dest1m 6.0 |
| Latin Bible chunks poured | whole | 127 | 0.442 | 0.4 | 0.813 | terra 5.8, super 5.4, non 5.1, autem 4.7 |

| Voynich context | Mode | Pages | T, all pages | z | T, subsets | Top units (excess pages) |
|---|---|---:|---:|---:|---:|---|
| herbal page heads | core | 127 | 0.567 | 2.2 | 0.854 | -oda-, -dai-, -pcho-, -pched- |
| herbal second-paragraph heads | core | 87 | 0.608 | 0.8 | 0.879 | -cho-, -ed-, -cheo-, -che- |
| other sections' page heads | core | 68 | 0.782 | 0.9 | 0.996 | -ai-, -pched-, -shed-, -shda- |
| herbal page heads | whole | 127 | 0.513 | 1.7 | 0.783 | sh.o.r, sh.e.y, sh.y, ch.a.r |
| herbal second-paragraph heads | whole | 87 | 0.614 | 1.2 | 0.830 | sh.o.l, sh.o.r, sh.e.d.y, t.ch.o.r |
| other sections' page heads | whole | 68 | 0.639 | -0.8 | 0.872 | o.p.ch.e.d.y, d.a.l, q.o.p.ch.e.d.y, s.a.i.n |

- Controls (formula found at z >= 4, plain in both modes and homophones in core mode; Bible chunks z < 3): pass.
- Planted formula's added excess on subsets over plain Pliny (core: homophone version; whole: plain spelling, since the homophone version randomises whole forms): core 2.627, whole 3.682.
- Rule, fixed before the run: per mode, supported if herbal page heads reach z >= 4 and D >= half the planted excess; refuted if D <= a quarter of it or z < 2; else undecided. Core mode is primary; both transcriptions.
- Voynich core: D = -0.142; refuted
- Voynich whole: D = -0.089; refuted
