# Surrogate power forecast for the F1871 check (exploratory)

Command: `python3.14 -B -s scripts/surrogate_junction_forecast.py`, exit 0. Planted German only, dev stretch, seed `1791-forecast-German-1`, laid on the first 11,000 tokens of Currier B. No Voynich text was solved.

| text | H | spread | keyed |
|---|---:|---:|---:|
| planted | +1.9143 | 0.3421 | 75% |
| planted J1 | +0.6024 | 0.0308 | 75% |
| planted J2 | +0.5898 | 0.0955 | 75% |
| planted J3 | +0.5940 | 0.1204 | 75% |
| null J0 | +0.5613 | 0.1282 | 75% |
| null J0 J1 | +0.6296 | 0.0895 | 75% |
| null J0 J2 | +0.6119 | 0.1136 | 75% |
| null J0 J3 | +0.5820 | 0.0783 | 75% |

Planted H exceeds its three surrogates by 1.31, against a spread of .34. The null text J0, a surrogate itself, scores below the highest of its own surrogates.
