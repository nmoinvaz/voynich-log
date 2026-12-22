## T386 test 1: a Galen degree slot at the head of herbal pages (ZL3b-n.txt)

Window: first 12 words of a paragraph; T = summed excess page hits of the top 16 units over the page's 12-word blocks aligned on that paragraph start (v2; null: a random block per page, 200 draws), per page; z against those draws. D = T(page heads) - max(T other contexts) on 40-page subsets (20 subsets).

| Text | Mode | Pages | T, all pages | z | T, subsets | Top units (excess pages) |
|---|---|---:|---:|---:|---:|---|
| Pliny poured (plain) | core | 127 | 0.655 | 7.2 | 0.945 | ua 14.4, s 8.8, iximu 7.3, ocan 6.4 |
| Pliny + formula, plain spelling | core | 127 | 3.622 | 58.7 | 3.757 | rad 90.6, s 83.9, umid 48.9, alid 48.7 |
| Pliny + formula, 3 homophones, ends varied | core | 127 | 3.415 | 61.4 | 3.606 | et1 35.2, in1 34.5, est2 32.7, gradu0 32.6 |
| Latin Bible chunks poured | core | 127 | 0.520 | 2.5 | 0.881 | o 9.2, upe 5.7, err 5.6, ua 5.2 |
| Pliny poured (plain) | whole | 127 | 0.632 | 6.0 | 0.936 | est 9.7, diximus 7.3, quae 7.3, uocant 6.4 |
| Pliny + formula, plain spelling | whole | 127 | 4.504 | 73.1 | 4.598 | gradu 90.6, est 84.8, in 62.5, et 50.8 |
| Pliny + formula, 3 homophones, ends varied | whole | 127 | 0.765 | 9.7 | 1.102 | bgradu0n 8.1, din0l 7.8, dest2n 7.3, dest1m 6.0 |
| Latin Bible chunks poured | whole | 127 | 0.436 | 0.5 | 0.800 | super 5.7, terra 5.6, non 5.3, autem 4.3 |

| Voynich context | Mode | Pages | T, all pages | z | T, subsets | Top units (excess pages) |
|---|---|---:|---:|---:|---:|---|
| herbal page heads | core | 127 | 0.582 | 2.5 | 0.839 | -oda-, -ol-, -pcho-, -dai- |
| herbal second-paragraph heads | core | 87 | 0.614 | 1.1 | 0.877 | -cho-, -ed-, -sho-, -cheo- |
| other sections' page heads | core | 68 | 0.791 | 0.8 | 0.994 | -ai-, -pched-, -shed-, -oked- |
| herbal page heads | whole | 127 | 0.537 | 2.2 | 0.809 | sh.o.r, sh.e.y, o.t.y, sh.o.l |
| herbal second-paragraph heads | whole | 87 | 0.596 | 0.8 | 0.837 | sh.o.r, sh.o.l, t.ch.o.r, k.ch.o.r |
| other sections' page heads | whole | 68 | 0.628 | -0.9 | 0.862 | o.p.ch.e.d.y, sh.e.y, q.o.p.ch.e.d.y, d.a.i.r |

- Controls (formula found at z >= 4, plain in both modes and homophones in core mode; Bible chunks z < 3): pass.
- Planted formula's added excess on subsets over plain Pliny (core: homophone version; whole: plain spelling, since the homophone version randomises whole forms): core 2.661, whole 3.662.
- Rule, fixed before the run: per mode, supported if herbal page heads reach z >= 4 and D >= half the planted excess; refuted if D <= a quarter of it or z < 2; else undecided. Core mode is primary; both transcriptions.
- Voynich core: D = -0.156; refuted
- Voynich whole: D = -0.053; refuted
