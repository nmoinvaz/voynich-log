# Surrogate power forecast for the F1871 check (exploratory)

Command: `python3.14 -B -s scripts/surrogate_junction_forecast.py`, exit 0. Planted German only, dev stretch, seed `1791-forecast-German-1`, laid on the first 11,000 tokens of Currier B. No Voynich text was solved.

| text | H | spread | keyed |
|---|---:|---:|---:|
planted: H +1.9143 spread 0.3421 keyed 75%
planted J1: H +0.6024 spread 0.0308 keyed 75%
planted J2: H +0.5898 spread 0.0955 keyed 75%
planted J3: H +0.5940 spread 0.1204 keyed 75%
null J0: H +0.5613 spread 0.1282 keyed 75%
null J0 J1: H +0.6296 spread 0.0895 keyed 75%
null J0 J2: H +0.6119 spread 0.1136 keyed 75%
null J0 J3: H +0.5820 spread 0.0783 keyed 75%

Planted H exceeds its three surrogates by 1.31, against a spread of .34. The null text J0, a surrogate itself, scores below the highest of its own surrogates.
