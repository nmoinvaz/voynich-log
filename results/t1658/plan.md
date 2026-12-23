# T1658 plan: recount of T1652 (sh-then-q link at a fixed place on the line)

Issue #1261. Independent review, Python 3.10 standard library, one process, below-normal priority.
No decoding: word counts and positions only. Written and pushed before any count.

## What has been read

- `results/t1652/README.md` and `plan.md` (origin/runs/i1255-t1652): every target value is known.
- `results/t1607/plan.md` (origin/runs/i1210-t1607).
- F689, the T1619 and T1652 task rows (T1652 has no row on either ref; the issue states the task).
- Issue #1261, the research AGENTS.md, the IT2a markup (locus types and characters), input digests.
- No t1652, t619 or t1607 script, nor anything they import. `results/t1600/plan.md` is not on the
  issue's list and is not read before the counts are saved.

## Exposure

- I wrote T1615 and T1640 (down-page drift, their own twins). Neither bears on the q-next link.
  Neither script is opened here.
- Handover notes from my earlier sessions name reader conventions of `t442_ivtff` (f r/v pages,
  first reading of `[a:b]`, `'` kept). IT2a has no brackets, braces, commas or apostrophes.

## Inputs

- `dl/ivtff/IT2a-n.txt`, SHA-256 `7f27a8b0...36fb5`, matches the T1652 plan.
- `dl/ivtff/GC2a-n.txt`, SHA-256 `b09570cb...6096f`, matches. Exploratory, after the counts.

## Method

Stated: `@P` and `+P` lines; words with `?` or `!` dropped, so the next word is the next kept one; lines
with 4 or more kept words; ch/sh twins with both forms 30 or more mid-line tokens; every twin token
with a next word; bin min(4, floor(5i/(n-1))) for word i and word i+1; next word's first letter `q`;
stratum (bin, next bin) counted if it holds both forms; gap = token-weighted mean of the stratum share
differences; unstratified over the same tokens; 10,000 permutations within twin x stratum,
`random.Random(1652)`, q count drawn from the hypergeometric law, p = (1 + at or above) / 10,001;
20 planted copies seeded `1652:planted:k`, labels permuted, each sh word's next word set to q with
probability .08, pass at p below .01.

## Blind conventions (my choices, before reading code)

- Words split at `.`, `,`, spaces, `<->` and `<~>`; other `<...>` removed; `[a:b]` first reading;
  braces and `'` removed; `@nnn;` kept as one unit.
- A twin pair is a type with `ch` and the type with exactly one of those `ch` written `sh`.
  Mid-line means not the first or last kept word of a kept line.
- All pages with P lines, fRos included.
- Currier language from the page header `$L`; same twin list and strata rule inside each language.
- Gap comparisons in the permutation null are exact integers.
- Forecast: added gap d = .08 (1 - q0), q0 the q share over the counted tokens; needed = 2.3263 x the
  exact null SD; share = Phi((d - needed) / sqrt(null var + plant var)).
- Planted copy's own null: `random.Random("1652:null:k")`, 10,000 permutations.
- The plant changes only the q flag of the next word, not its type.

A step these files leave open takes the reviewed code's convention once the blind counts are pushed.
Each goes in the unstated-steps table with its effect, and the numbers are judged under it.

## Deciding values and tolerances (IT2a)

| Row | Target | Match |
|---|---|---|
| D1 twin pairs | 18 | exact |
| D2 tokens sh / ch | 1,799 / 2,555 | exact |
| D3 q after sh / ch | 626 / 527 | exact |
| D4 unstratified / stratified gap | +14.17 / +14.12 | exact to 2 decimals |
| D5 share | 0.997 | exact to 3 decimals |
| D6 p | .0001, 10,000 permutations | 4 SE rule, half digit .00005; bar below .01 |
| D7 planted copies passing | 20 of 20 | 4 SE rule on the share of 20, half digit .025; gate 18 |
| D8 forecast share | .963 | exact to 3 decimals (normal approximation, no draws) |
| D9 Currier A tokens, gap | 551 / 925, +8.97 | exact |
| D10 Currier B tokens, gap | 1,224 / 1,604, +14.64 | exact |
| D11 call | supported | follows from T1652's verdict table |

4 SE rule: |own - target| <= 4 sqrt(SE_t^2 + SE_o^2) + half digit, SE = sqrt(p(1-p)/n). At 0, 1 or the
floor, p is pooled: (hits_t + hits_o + 1)/(n_t + n_o + 2). With both p runs at no hits the bound on own p
is about .00055. With 20 of 20 in both planted runs the bound is about 15.6 of 20.

Not deciding: null mean +3.77 (4 SE on the mean, half digit .005), corrected gaps +11.54 / +10.35,
planted gap 5.36, needed gap 3.01, the A and B unstratified gaps, the bins table, and GC2a (+14.18,
share 1.000, exploratory).

## Verdict

supported if D1 to D11 match and the gate and call follow; refuted if one fails, with a concrete case;
undecided if a check cannot run. Values that depend on set or dict order are run under
`PYTHONHASHSEED` 0 to 4. Two full runs must be byte-identical.
