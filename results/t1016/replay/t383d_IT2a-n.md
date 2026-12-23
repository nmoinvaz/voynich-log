## T383d: overmarks as abbreviation signs (voynich_20261028/data/IT2a-n.txt)

Twin pairs (marked w1, unmarked w0, both >= 5 tokens). DiD = how much closer w1 is than w0 to the longer words (w0 plus one glyph), minus the same for same-length words (one glyph of w0 substituted). Shorter: the same for words with one glyph of w0 deleted. z against 2000 sign flips per pair.

| Text | Pairs | Mean DiD (longer) | z | Pairs with shorter words | Mean (shorter) | z |
|---|---:|---:|---:|---:|---:|---:|
| latin_abbrev | 15 | +0.0770 | 2.3 | 6 | +0.0219 | 0.8 |
| latin_random | 123 | +0.0218 | 3.9 | 67 | +0.0184 | 2.4 |
| voynich_planted_plume | 72 | +0.0095 | 1.5 | 72 | -0.0035 | -0.5 |
| voynich_AB_plume | 85 | +0.0024 | 0.5 | 85 | -0.0093 | -1.7 |
| voynich_AB_loop-t | 105 | -0.0032 | -0.6 | 104 | -0.0148 | -2.5 |
| voynich_AB_loop-k | 88 | -0.0104 | -1.7 | 87 | -0.0034 | -0.5 |
| voynich_AB_bench | 45 | -0.0273 | -3.1 | 45 | -0.0364 | -2.9 |
| voynich_A_plume | 25 | +0.0016 | 0.1 | 24 | -0.0163 | -1.2 |
| voynich_A_loop-t | 36 | -0.0177 | -1.5 | 33 | -0.0213 | -1.9 |
| voynich_A_loop-k | 31 | -0.0324 | -2.1 | 31 | -0.0120 | -1.1 |
| voynich_A_bench | 20 | -0.0302 | -1.6 | 20 | -0.0241 | -1.3 |
| voynich_B_plume | 54 | -0.0059 | -0.8 | 54 | -0.0026 | -0.3 |
| voynich_B_loop-t | 73 | -0.0011 | -0.2 | 70 | -0.0084 | -0.9 |
| voynich_B_loop-k | 55 | -0.0136 | -1.5 | 54 | +0.0067 | 0.8 |
| voynich_B_bench | 16 | -0.0241 | -1.2 | 16 | -0.0243 | -1.1 |

Top pairs by DiD (A+B):

- plume: `shedal`/`chedal` +0.124; `sheeky`/`cheeky` +0.107; `sshey`/`schey` +0.103; `shed`/`ched` +0.100; `shos`/`chos` +0.063
- loop-t: `otshey`/`okshey` +0.206; `tshey`/`kshey` +0.145; `oteeey`/`okeeey` +0.109; `qotchdy`/`qokchdy` +0.102; `yteedy`/`ykeedy` +0.093
- loop-k: `qokeey`/`qoteey` +0.168; `kair`/`tair` +0.126; `okcho`/`otcho` +0.102; `qokeo`/`qoteo` +0.087; `ykedy`/`ytedy` +0.069
- bench: `qockhol`/`qokol` +0.127; `cthor`/`tor` +0.074; `checkhey`/`chekey` +0.055; `cthedy`/`tedy` +0.046; `shecthy`/`shety` +0.041

- Controls pass: False (Latin abbreviation z >= 5, Latin random |z| < 5, planted Voynich plume z >= 5).
- Rule, fixed before the run: a class acts as an abbreviation sign if its A+B mean DiD > 0 with z >= 5 in both transcriptions; refuted if z < 2 in both; undecided otherwise. A and B rows and the shorter-word column are descriptive. Cross-transcription verdict in t383d.md.
