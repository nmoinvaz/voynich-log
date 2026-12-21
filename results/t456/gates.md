## T456: edge MI and singleton share gates

Pass = within 25% of the Voynich value at n tokens.

### Against ZL all (verdict)

| Text | Tokens | n | Edge MI | Voynich | Singletons | Voynich | Edge gate | Singleton gate | Passes |
|---|---:|---:|---:|---:|---:|---:|---|---|---|
| Voynich ZL | 34,737 | 34,737 | 0.188 | 0.188 | 0.680 | 0.680 | pass | pass | yes |
| Voynich ZL A | 11,194 | 11,194 | 0.132 | 0.145 | 0.688 | 0.690 | pass | pass | yes |
| Voynich ZL B | 22,996 | 22,996 | 0.241 | 0.170 | 0.679 | 0.679 | fail | pass | no |
| IT2a (EVA) | 34,411 | 34,411 | 0.173 | 0.188 | 0.678 | 0.679 | pass | pass | yes |
| GC2a (v101) | 36,620 | 34,737 | 0.222 | 0.188 | 0.711 | 0.680 | pass | pass | yes |
| Timm | 10,832 | 10,832 | 0.011 | 0.147 | 0.539 | 0.687 | fail | pass | no |
| Timm poured | 10,477 | 10,477 | 0.021 | 0.148 | 0.542 | 0.690 | fail | pass | no |
| Naibbe | 34,737 | 34,737 | 0.003 | 0.188 | 0.407 | 0.680 | fail | fail | no |
| Latin Bible plain | 34,737 | 34,737 | 0.026 | 0.188 | 0.595 | 0.680 | fail | pass | no |
| Latin Bible light | 34,737 | 34,737 | 0.101 | 0.188 | 0.595 | 0.680 | fail | pass | no |
| Latin Bible heavy | 34,737 | 34,737 | 0.104 | 0.188 | 0.584 | 0.680 | fail | pass | no |
| Latin Pliny plain | 34,737 | 34,737 | 0.036 | 0.188 | 0.701 | 0.680 | fail | pass | no |
| Latin Pliny light | 34,737 | 34,737 | 0.061 | 0.188 | 0.701 | 0.680 | fail | pass | no |
| Latin Pliny heavy | 34,737 | 34,737 | 0.064 | 0.188 | 0.692 | 0.680 | fail | pass | no |
| Italian Bible plain | 34,737 | 34,737 | 0.073 | 0.188 | 0.519 | 0.680 | fail | pass | no |

### Against Currier A

| Text | Tokens | n | Edge MI | Voynich | Singletons | Voynich | Edge gate | Singleton gate | Passes |
|---|---:|---:|---:|---:|---:|---:|---|---|---|
| Voynich ZL | 34,737 | 11,194 | 0.145 | 0.132 | 0.690 | 0.688 | pass | pass | yes |
| Voynich ZL A | 11,194 | 11,194 | 0.132 | 0.132 | 0.688 | 0.688 | pass | pass | yes |
| Voynich ZL B | 22,996 | 11,194 | 0.243 | 0.132 | 0.684 | 0.688 | fail | pass | no |
| IT2a (EVA) | 34,411 | 11,194 | 0.118 | 0.132 | 0.695 | 0.688 | pass | pass | yes |
| GC2a (v101) | 36,620 | 11,194 | 0.156 | 0.132 | 0.734 | 0.688 | pass | pass | yes |
| Timm | 10,832 | 10,832 | 0.011 | 0.127 | 0.539 | 0.690 | fail | pass | no |
| Timm poured | 10,477 | 10,477 | 0.021 | 0.127 | 0.542 | 0.692 | fail | pass | no |
| Naibbe | 34,737 | 11,194 | 0.004 | 0.132 | 0.589 | 0.688 | fail | pass | no |
| Latin Bible plain | 34,737 | 11,194 | 0.048 | 0.132 | 0.603 | 0.688 | fail | pass | no |
| Latin Bible light | 34,737 | 11,194 | 0.142 | 0.132 | 0.603 | 0.688 | pass | pass | yes |
| Latin Bible heavy | 34,737 | 11,194 | 0.146 | 0.132 | 0.600 | 0.688 | pass | pass | yes |
| Latin Pliny plain | 34,737 | 11,194 | 0.050 | 0.132 | 0.744 | 0.688 | fail | pass | no |
| Latin Pliny light | 34,737 | 11,194 | 0.082 | 0.132 | 0.744 | 0.688 | fail | pass | no |
| Latin Pliny heavy | 34,737 | 11,194 | 0.085 | 0.132 | 0.736 | 0.688 | fail | pass | no |
| Italian Bible plain | 34,737 | 11,194 | 0.080 | 0.132 | 0.549 | 0.688 | fail | pass | no |

### Against Currier B

| Text | Tokens | n | Edge MI | Voynich | Singletons | Voynich | Edge gate | Singleton gate | Passes |
|---|---:|---:|---:|---:|---:|---:|---|---|---|
| Voynich ZL | 34,737 | 22,996 | 0.170 | 0.241 | 0.679 | 0.679 | fail | pass | no |
| Voynich ZL A | 11,194 | 11,194 | 0.132 | 0.243 | 0.688 | 0.684 | fail | pass | no |
| Voynich ZL B | 22,996 | 22,996 | 0.241 | 0.241 | 0.679 | 0.679 | pass | pass | yes |
| IT2a (EVA) | 34,411 | 22,996 | 0.155 | 0.241 | 0.682 | 0.679 | fail | pass | no |
| GC2a (v101) | 36,620 | 22,996 | 0.193 | 0.241 | 0.715 | 0.679 | pass | pass | yes |
| Timm | 10,832 | 10,832 | 0.011 | 0.244 | 0.539 | 0.685 | fail | pass | no |
| Timm poured | 10,477 | 10,477 | 0.021 | 0.247 | 0.542 | 0.686 | fail | pass | no |
| Naibbe | 34,737 | 22,996 | 0.004 | 0.241 | 0.475 | 0.679 | fail | fail | no |
| Latin Bible plain | 34,737 | 22,996 | 0.028 | 0.241 | 0.608 | 0.679 | fail | pass | no |
| Latin Bible light | 34,737 | 22,996 | 0.102 | 0.241 | 0.608 | 0.679 | fail | pass | no |
| Latin Bible heavy | 34,737 | 22,996 | 0.107 | 0.241 | 0.599 | 0.679 | fail | pass | no |
| Latin Pliny plain | 34,737 | 22,996 | 0.052 | 0.241 | 0.719 | 0.679 | fail | pass | no |
| Latin Pliny light | 34,737 | 22,996 | 0.085 | 0.241 | 0.719 | 0.679 | fail | pass | no |
| Latin Pliny heavy | 34,737 | 22,996 | 0.089 | 0.241 | 0.710 | 0.679 | fail | pass | no |
| Italian Bible plain | 34,737 | 22,996 | 0.071 | 0.241 | 0.520 | 0.679 | fail | pass | no |

### Against ZL all at 10,000 tokens

| Text | Tokens | n | Edge MI | Voynich | Singletons | Voynich | Edge gate | Singleton gate | Passes |
|---|---:|---:|---:|---:|---:|---:|---|---|---|
| Voynich ZL | 34,737 | 10,000 | 0.149 | 0.149 | 0.685 | 0.685 | pass | pass | yes |
| Voynich ZL A | 11,194 | 10,000 | 0.130 | 0.149 | 0.692 | 0.685 | pass | pass | yes |
| Voynich ZL B | 22,996 | 10,000 | 0.247 | 0.149 | 0.687 | 0.685 | fail | pass | no |
| IT2a (EVA) | 34,411 | 10,000 | 0.116 | 0.149 | 0.688 | 0.685 | pass | pass | yes |
| GC2a (v101) | 36,620 | 10,000 | 0.155 | 0.149 | 0.733 | 0.685 | pass | pass | yes |
| Timm | 10,832 | 10,000 | 0.013 | 0.149 | 0.546 | 0.685 | fail | pass | no |
| Timm poured | 10,477 | 10,000 | 0.022 | 0.149 | 0.546 | 0.685 | fail | pass | no |
| Naibbe | 34,737 | 10,000 | 0.004 | 0.149 | 0.607 | 0.685 | fail | pass | no |
| Latin Bible plain | 34,737 | 10,000 | 0.051 | 0.149 | 0.604 | 0.685 | fail | pass | no |
| Latin Bible light | 34,737 | 10,000 | 0.148 | 0.149 | 0.604 | 0.685 | pass | pass | yes |
| Latin Bible heavy | 34,737 | 10,000 | 0.152 | 0.149 | 0.602 | 0.685 | pass | pass | yes |
| Latin Pliny plain | 34,737 | 10,000 | 0.050 | 0.149 | 0.745 | 0.685 | fail | pass | no |
| Latin Pliny light | 34,737 | 10,000 | 0.087 | 0.149 | 0.745 | 0.685 | fail | pass | no |
| Latin Pliny heavy | 34,737 | 10,000 | 0.087 | 0.149 | 0.738 | 0.685 | fail | pass | no |
| Italian Bible plain | 34,737 | 10,000 | 0.078 | 0.149 | 0.558 | 0.685 | fail | pass | no |

## Verdict

Accepted by the fixed rule: ZL replicates, and Timm and Naibbe each fail a gate against ZL all.

- The edge gate does the work. Timm (.011 of .147) and Naibbe (.003 of .188) fail it.
- The singleton gate fails only Naibbe, and only at 23,000 tokens or more. Below about 11,000
  tokens every text here is within 25%.

Limits (exploratory, seen after scoring):

- Currier B fails the edge gate against ZL all (.241 vs .170), and A and IT2a fail it against B.
  The band is narrower than the manuscript's own spread. Compare a candidate with the language it
  imitates.
- Against A, and against ZL all at 10,000 tokens, abbreviated Latin Bible passes both gates
  (.142-.152 bits, 60% singletons). Pliny does not, and neither does at full length.
- The Voynich reference at n tokens is its first n, so it is mostly herbal A when n is near 10,000.
