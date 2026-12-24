# Edge-only and position-only surrogate forecast (exploratory)

Command: `python3.14 -B -s scripts/surrogate_split_forecast.py`, exit 0. German model, T1786's solver setting, 3 surrogates of each kind. No Voynich text was solved.

| control | H | edge-only mean (range) | position-only mean (range) | line shuffles mean | edge minus position |
|---|---:|---|---|---:|---:|
| junction text | 0.716 | 0.760 (0.713 to 0.786) | 0.599 (0.581 to 0.623) | 0.632 | +0.161 |
| position text | 0.718 | 0.631 (0.618 to 0.645) | 0.725 (0.700 to 0.738) | 0.570 | -0.094 |
| planted German | 1.975 | 0.631 (0.606 to 0.644) | 0.560 (0.512 to 0.608) | 0.671 | +0.071 |

Mean standard deviation of H between surrogates of one kind, the two no-message controls: 0.024. With 5 surrogates of each kind the difference of means has a standard error of about 0.015, so a margin of .05 is about 3.2 standard errors.

T1791's rule (beat every surrogate by more than the restart spread) reads both no-message controls as neither: their order moves H by about .1, the size of the spread. Comparing the two kinds' means reads the junction text as edge (+.16) and the position text as position (-.09).
