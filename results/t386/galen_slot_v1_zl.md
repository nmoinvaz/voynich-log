## T386 test 1: a Galen degree slot at the head of herbal pages (ZL3b-n.txt)

Window: first 12 words of a paragraph; T = summed excess page hits of the top 16 units over random 12-word windows of the same pages (200 draws), per page; z against those draws. D = T(page heads) - max(T other contexts) on 40-page subsets (20 subsets).

| Text | Mode | Pages | T, all pages | z | T, subsets | Top units (excess pages) |
|---|---|---:|---:|---:|---:|---|
| Pliny poured (plain) | core | 127 | 0.798 | 12.2 | 1.076 | ua 16.8, s 11.2, iximu 8.8, ener 8.6 |
| Pliny + formula, plain spelling | core | 127 | 4.314 | 97.5 | 4.559 | rad 108.0, s 100.0, umid 58.0, alid 58.0 |
| Pliny + formula, 3 homophones, ends varied | core | 127 | 4.047 | 99.6 | 4.147 | et1 42.0, in1 41.0, gradu0 39.0, est2 39.0 |
| Latin Bible chunks poured | core | 127 | 0.616 | 4.8 | 1.031 | o 11.9, err 7.2, ua 6.4, ute 6.1 |
| Pliny poured (plain) | whole | 127 | 0.781 | 10.3 | 1.134 | est 12.7, diximus 8.6, genera 8.3, uocant 8.2 |
| Pliny + formula, plain spelling | whole | 127 | 5.361 | 128.5 | 5.476 | gradu 108.0, est 101.1, in 74.2, et 60.1 |
| Pliny + formula, 3 homophones, ends varied | whole | 127 | 0.906 | 12.9 | 1.297 | bgradu0n 10.0, din0l 9.0, dest2n 9.0, get0l 7.0 |
| Latin Bible chunks poured | whole | 127 | 0.527 | 2.7 | 0.955 | terra 7.2, super 6.0, non 5.9, autem 5.3 |

- Controls (formula found at z >= 4, plain in both modes and homophones in core mode; Bible chunks z < 3): FAIL.
- Planted formula's added excess on subsets (homophone version minus plain Pliny): core 3.071, whole 0.163.
- Rule, fixed before the run: per mode, supported if herbal page heads reach z >= 4 and D >= half the planted excess; refuted if D <= a quarter of it or z < 2; else undecided. Core mode is primary; both transcriptions.
- Verdict: control-failed
