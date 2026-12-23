## T383d: overmarks as abbreviation signs (voynich_20261028/data/ZL3b-n.txt)

Twin pairs (marked w1, unmarked w0, both >= 5 tokens). DiD = how much closer w1 is than w0 to the longer words (w0 plus one glyph), minus the same for same-length words (one glyph of w0 substituted). Shorter: the same for words with one glyph of w0 deleted. z against 2000 sign flips per pair.

| Text | Pairs | Mean DiD (longer) | z | Pairs with shorter words | Mean (shorter) | z |
|---|---:|---:|---:|---:|---:|---:|
| latin_abbrev | 15 | +0.0779 | 2.2 | 6 | -0.0082 | -0.3 |
| latin_random | 119 | +0.0210 | 3.2 | 65 | +0.0116 | 1.4 |
| voynich_planted_plume | 77 | +0.0065 | 1.1 | 74 | +0.0052 | 0.8 |
| voynich_AB_plume | 81 | +0.0055 | 1.0 | 79 | -0.0089 | -1.4 |
| voynich_AB_loop-t | 107 | -0.0006 | -0.1 | 106 | -0.0161 | -2.6 |
| voynich_AB_loop-k | 87 | -0.0166 | -2.6 | 85 | -0.0010 | -0.2 |
| voynich_AB_bench | 42 | -0.0300 | -2.8 | 42 | -0.0326 | -2.6 |
| voynich_A_plume | 23 | +0.0019 | 0.2 | 22 | -0.0105 | -0.8 |
| voynich_A_loop-t | 33 | +0.0140 | 1.2 | 30 | -0.0059 | -0.5 |
| voynich_A_loop-k | 30 | -0.0349 | -2.5 | 30 | -0.0140 | -1.1 |
| voynich_A_bench | 21 | -0.0271 | -1.6 | 21 | -0.0404 | -2.5 |
| voynich_B_plume | 54 | -0.0021 | -0.2 | 52 | -0.0024 | -0.3 |
| voynich_B_loop-t | 69 | -0.0013 | -0.2 | 67 | -0.0194 | -2.0 |
| voynich_B_loop-k | 53 | -0.0098 | -1.3 | 53 | +0.0170 | 1.9 |
| voynich_B_bench | 15 | -0.0405 | -1.9 | 15 | -0.0170 | -0.8 |

Top pairs by DiD (A+B):

- plume: `shedal`/`chedal` +0.124; `sheeky`/`cheeky` +0.107; `sheeo`/`cheeo` +0.097; `sshey`/`schey` +0.091; `shos`/`chos` +0.084
- loop-t: `otshey`/`okshey` +0.211; `otchor`/`okchor` +0.124; `tshey`/`kshey` +0.107; `yteedy`/`ykeedy` +0.105; `qoto`/`qoko` +0.093
- loop-k: `qokeey`/`qoteey` +0.203; `ykor`/`ytor` +0.131; `kair`/`tair` +0.083; `ykedy`/`ytedy` +0.061; `qokedy`/`qotedy` +0.059
- bench: `qockhol`/`qokol` +0.133; `cthor`/`tor` +0.089; `cthedy`/`tedy` +0.064; `ockhy`/`oky` +0.046; `shecthy`/`shety` +0.031

- Controls pass: False (Latin abbreviation z >= 5, Latin random |z| < 5, planted Voynich plume z >= 5).
- Rule, fixed before the run: a class acts as an abbreviation sign if its A+B mean DiD > 0 with z >= 5 in both transcriptions; refuted if z < 2 in both; undecided otherwise. A and B rows and the shorter-word column are descriptive. Cross-transcription verdict in t383d.md.
