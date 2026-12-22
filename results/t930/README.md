# T930 · Do v101's sh and rare shape splits stay with the word?

**Refuted, both questions.** In Claston's v101 reading, a word that leans toward a shape in one half
of the book does not lean toward it in the other. This holds for the `sh` shapes (p = .815) and for
the rare `o`, `y` and `r` shapes together (p = .199).

The claim is about v101's shapes only. It says nothing about whether EVA counts are right.

![S above its shuffle mean for each test](t930.svg)

[Plan](plan.md) · [Score](score.json) · [Gate](gate.json) · [Natural repeat](natural.json)

## Result

| Measure | sh | rare o, y, r |
|---|---:|---:|
| tokens in mixed strata | 2,499 | 30,378 |
| word types compared, per family | 37 | 223, 234, 65 |
| S | -5.4 | 13.3 |
| S at the shuffle's 99% point | 14.3 | 39.0 |
| correlation of z across halves | -.156 | .056 |
| p, one-sided | .815 | .199 |
| verdict | refuted | refuted |

`sh` is code `2` against `3 5 % + !`. Rare is `A` against `o`, `(` against `9`, and `x Y` against
`y`, with S summed over the three.

## Beside, no verdict

| Test | S | p |
|---|---:|---:|
| `o` alone | 1.2 | .436 |
| `y` alone | 8.1 | .236 |
| `r` alone | 4.0 | .206 |
| `sh`, two glyphs of context | 2.3 | .286 |
| rare, two glyphs of context | 0.4 | .478 |
| EVA `k` and `t` as one sign | 195.0 | .0001 |
| EVA `ch` and `sh` as one sign | 64.9 | .0001 |

The last two rows merge two EVA letters and test them like shapes. Both are tied to the word, so the
manuscript can show such a tie. Their minority shares are .35 and .31, close to `sh` (.27) and far
above the rare shapes (.02).

## Gate

Passed on stand-in labels, and committed before the real score. The stand-ins take only each
stratum's share from the real labels. 200 runs per arm. A run is called at p <= .01.

| Plant | SD (logit) | Bar | Called, sh | Called, rare |
|---|---:|---|---:|---:|
| word preference | .75 | >= 160 | 194 | 183 |
| none | 0 | <= 16 | 2 | 2 |
| local copying, page x word | 1 | <= 16 | 6 | 3 |
| line drift | 1 | <= 16 | 1 | 3 |

## Natural-text repeat

Latin Bible words in GC's paragraph layout, two letters written as one sign, same strata.

| Case | S | p | Called | Expected |
|---|---:|---:|---|---|
| t/c | 1001.4 | .0001 | yes | yes |
| i/b | 66.5 | .0001 | yes | yes |
| e/o | 773.5 | .0001 | yes | yes |
| long s placed by position | 0.0 | 1.0 | no | no |

## Limits

- A refutation excludes word preferences of SD .75 logit or more, at the power in the gate. Smaller
  ones can be missed.
- The plant spreads the preference over every type, and over all three rare families at once. Power
  for a preference in a few types, or in one rare family, was not measured.
- Only types with 3+ tokens in each half count.
- Only v101 records these shapes, so there is no second transcription.
- A shape tied to the page, the line position or the neighboring glyphs is held fixed here and not
  tested.

## Choices the rule left open

The [plan](plan.md) lists them: what a glyph of context is, which codes make up `k/t` and `ch/sh`,
and how the Q2 null is summed. All were committed before the score.

## Reproduction

From the worktree root:

```sh
scripts/t930_run.sh fixture
scripts/t930_run.sh natural
scripts/t930_run.sh gate
scripts/t930_run.sh score
uv run --python python3.14 python scripts/t930_graph.py
```

Reruns of `natural`, `gate` and `score`, with and without `-I`, wrote the same files. Set
`T930_PY_FLAGS=` for the run without it.
