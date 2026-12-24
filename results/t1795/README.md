# T1795: a junction step set on the edge excess alone

**Verdict: refuted.** With the junction step set so its edge excess matches the section's (beta 1 in Currier A, 1.25 in B), the copying scribe still misses more of the other 25 traits: 16 against 12 in A, 15 against 12 in B. The gate passed 8 of 8, and the verdict holds under hash seeds 0 to 4.

Rule: [plan.md](plan.md). Every trait by model and section: [tables.md](tables.md). Data: [manuscript.json](manuscript.json), [gate.json](gate.json).

![Traits missed, and edge excess by beta](misses.svg)

## Deciding values

M is the number of the 25 traits missed in 3 or more of seeds 11 to 15.

| section | beta | M copying | M combined | supported needs | refuted needs | reading |
|---|---:|---:|---:|---|---|---|
| A | 1 | 12 | 16 | combined ≤ 10 | combined ≥ 12 | refuted |
| B | 1.25 | 12 | 15 | combined ≤ 10 | combined ≥ 12 | refuted |

## The edge excess was matched

| section | manuscript | beta picked, seeds 1 to 3 | combined, seeds 11 to 15 | copying only, seeds 11 to 15 |
|---|---:|---:|---:|---:|
| A | .119 | .123 | .138 | .061 |
| B | .225 | .249 | .246 | .064 |

The edge trait of the combined scribe matches in 5 of 5 seeds in both sections. It is fitted, so it is not scored.

## Gate

Planted targets written by the scribe itself. All 8 passed under each of the five hash seeds.

| section | target | seed | beta picked | M copying | M combined | reading | bar | result |
|---|---|---:|---:|---:|---:|---|---|---|
| B | combined | 98 | 1 | 9 | 1 | supported | beta 1, supported | passed |
| B | combined | 100 | 1 | 8 | 3 | supported | beta 1, supported | passed |
| B | copying | 98 | .5 | 1 | 6 | refuted | refuted | passed |
| B | copying | 100 | .5 | 4 | 8 | refuted | refuted | passed |
| A | combined | 98 | 1 | 9 | 2 | supported | beta 1, supported | passed |
| A | combined | 100 | 1 | 9 | 4 | supported | beta 1, supported | passed |
| A | copying | 98 | .5 | 3 | 10 | refuted | refuted | passed |
| A | copying | 100 | .5 | 4 | 8 | refuted | refuted | passed |

## What the step fixes and breaks

A trait is fixed if copying misses it and combined does not. It is broken in the reverse case.

| section | fixed | broken |
|---|---|---|
| A | none | `G`, `R`, `halves`, `wordmi` |
| B | `U_space` | `repetition_immediate_rapport`, `suites_repetees_rapport`, `fin_de_ligne_bits`, `sens_ordre_des_mots_ecart` |

- `R` is edge excess over within-word glyph MI. It is missed high although edge matches, because the scribe's words carry less within-word MI than the manuscript's. Edge over `R`, median of seeds 11 to 15: 1.16 against 1.41 in A, 1.24 against 1.64 in B. Copying alone gives .91 and .95, so the step raises it but not far enough.
- `S` is missed by both models in both sections, at 0.
- `mots_existants`, `formes_existantes`, `types_par_mot`, `types`, `entropie_signe_suivant_bits` and `drift` are missed by both models in both sections.
- A weaker step than T1794's beta 2 lowers the combined scribe's misses from 18 to 16 in A and stays at 15 in B, both counted on these 25 traits. It does not get below copying alone.

## Hash seeds and reruns

- `gate.json`, `gate.txt`, `manuscript.json`, `manuscript.txt` and `selftest.txt` are byte-identical between parent hash seeds 0 and 1.
- Only `sens_ordre_des_mots_ecart` depends on the seed. It was computed under hash seeds 0 to 4 and moves by at most .004 on the manuscript step's texts.
- No manuscript count or reading changes with the seed.
- The copying texts are those of T1794 (same sha256, 10 of 10).

## Commands

All runs under `nice -n 10`, Python 3.14, 2 workers. `t1795_run.sh` runs each step under `PYTHONHASHSEED` 0 and 1, then `cmp`s the outputs.

| command | exit |
|---|---:|
| `git diff faf679ab -- scripts/copyjunction.py` (empty) | 0 |
| `scripts/t1795_run.sh selftest <scratch>` | 0 |
| `scripts/t1795_run.sh gate <scratch>` | 0 |
| `scripts/t1795_run.sh manuscript <scratch>` | 0 |
| `python3.14 -B -s scripts/t1795_report.py manuscript` | 0 |

## Limits

- The junction step reads the section's own last-to-first ratio and first glyphs, and beta is set on the section's edge excess. R, S and U_space are partly built in. The step still misses R and S.
- T287's settings were tuned on Currier B's S79 measures.
- A model text has one paragraph per page. The manuscript keeps its paragraphs.
- `G` and `removed` read the first 11,000 words of each text.
- The verdict is about this scribe and this step. It does not test a step that also changes how words are built inside.
- The gate shows the rule tells the two models apart. It does not show either is near the manuscript: the combined scribe misses 1 to 4 traits against its own planted texts at beta 1 and 15 to 16 against the manuscript.
- The copying scribe's 12 misses were already known from T1794, as the plan says.

## What the plan got wrong

Nothing that changes a value or a reading.
