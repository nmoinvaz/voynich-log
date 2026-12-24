## T386 test 1: a Galen degree slot at the head of herbal pages (ZL3b-n.txt)

Window: first 12 words of a paragraph; T = summed excess page hits of the top 16 units over the page's 12-word blocks aligned on that paragraph start (v2; null: a random block per page, 200 draws), per page; z against those draws. D = T(page heads) - max(T other contexts) on 40-page subsets (20 subsets).

| Text | Mode | Pages | T, all pages | z | T, subsets | Top units (excess pages) |
|---|---|---:|---:|---:|---:|---|
| Pliny poured (plain) | core | 127 | 0.655 | 7.3 | 0.942 | ua 14.4, s 8.7, iximu 7.3, ocan 6.4 |
| Pliny + formula, plain spelling | core | 127 | 3.621 | 59.5 | 3.765 | rad 90.6, s 83.9, umid 48.8, alid 48.7 |
| Pliny + formula, 3 homophones, ends varied | core | 127 | 3.414 | 65.1 | 3.555 | et1 35.2, in1 34.5, est2 32.7, gradu0 32.6 |
| Latin Bible chunks poured | core | 127 | 0.518 | 2.6 | 0.853 | o 9.2, upe 5.7, err 5.6, ua 5.1 |
| Pliny poured (plain) | whole | 127 | 0.633 | 5.7 | 0.921 | est 9.6, diximus 7.3, quae 7.3, uocant 6.4 |
| Pliny + formula, plain spelling | whole | 127 | 4.503 | 55.3 | 4.589 | gradu 90.6, est 84.8, in 62.4, et 50.9 |
| Pliny + formula, 3 homophones, ends varied | whole | 127 | 0.764 | 9.7 | 1.109 | bgradu0n 8.1, din0l 7.8, dest2n 7.3, dest1m 6.0 |
| Latin Bible chunks poured | whole | 127 | 0.436 | 0.4 | 0.808 | super 5.7, terra 5.6, non 5.3, autem 4.3 |

| Voynich context | Mode | Pages | T, all pages | z | T, subsets | Top units (excess pages) |
|---|---|---:|---:|---:|---:|---|
| herbal page heads | core | 127 | 0.581 | 2.4 | 0.873 | -oda-, -ol-, -pcho-, -dai- |
| herbal second-paragraph heads | core | 87 | 0.605 | 1.1 | 0.848 | -cho-, -ed-, -sho-, -cheo- |
| other sections' page heads | core | 68 | 0.782 | 0.8 | 1.014 | -pched-, -ai-, -shed-, -pa- |
| herbal page heads | whole | 127 | 0.552 | 2.0 | 0.815 | sh.o.r, sh.e.y, sh.y, o.t.y |
| herbal second-paragraph heads | whole | 87 | 0.618 | 1.1 | 0.870 | sh.o.r, sh.o.l, t.ch.o.r, k.ch.o.r |
| other sections' page heads | whole | 68 | 0.642 | -0.8 | 0.865 | o.p.ch.e.d.y, sh.e.y, q.o.p.ch.e.d.y, o.t.ch.e.d.y |

- Controls (formula found at z >= 4, plain in both modes and homophones in core mode; Bible chunks z < 3): pass.
- Planted formula's added excess on subsets over plain Pliny (core: homophone version; whole: plain spelling, since the homophone version randomises whole forms): core 2.613, whole 3.669.
- Rule, fixed before the run: per mode, supported if herbal page heads reach z >= 4 and D >= half the planted excess; refuted if D <= a quarter of it or z < 2; else undecided. Core mode is primary; both transcriptions.
- Voynich core: D = -0.141; refuted
- Voynich whole: D = -0.055; refuted
