# T1776: does merging the variant glyphs strengthen word links?

**Verdict: supported** (issue #1382, rule in `plan.md`). The merge raises the link between
neighboring words by 93% in Currier A and 64% in Currier B (IT2a). None of 77 languages gains more
than 6.4%.

This does not show that the edge glyphs are free spelling choices. See "Limits".

![G against the share of types removed](t1776.svg)

## Deciding values

G is the link after the merge over the link before.

| Value | Measured | Bar | Met |
|---|---:|---|---|
| IT2a A, G | 1.9261 | above 1.3 | yes |
| IT2a A, G | 1.9261 | above the languages' 95th percentile, 1.0031 | yes |
| IT2a B, G | 1.6408 | above 1.3 | yes |
| IT2a B, G | 1.6408 | above the languages' 95th percentile, 1.0031 | yes |
| Refute test, A and B | 1.9261, 1.6408 | at or below the median, 0.8380 | no |
| Languages with a G | 77 | at least 70 | yes |

## Gate

| Arm | G over 5 seeds | Bar | Passed |
|---|---|---|---|
| Planted Latin | 2.46 to 2.69 | at least 1.3 | 5 of 5 |
| Raw Latin | 0.915 to 0.937 | at most 1.0 | 5 of 5 |

## Not deciding

| Text | Types before | Types after | One-off after | Link before | Link after | G |
|---|---:|---:|---:|---:|---:|---:|
| IT2a A | 3228 | 1189 | 61.0% | 0.0789 | 0.1519 | 1.9261 |
| IT2a B | 2593 | 1036 | 58.8% | 0.1584 | 0.2598 | 1.6408 |
| ZL3b A (seen) | 3169 | 1175 | 59.1% | 0.0958 | 0.1628 | 1.6993 |
| ZL3b B (seen) | 2529 | 1036 | 61.8% | 0.1677 | 0.2505 | 1.4934 |
| Italian (seen) | 1936 | 1432 | 52.4% | 0.7304 | 0.5712 | 0.7820 |

IT2a over shuffle seeds 1776 to 1780: A from 1.86 to 2.02, B from 1.56 to 1.64. Every value clears
both bars.

The highest languages are Zulu-NT 1.064, Xhosa 1.057 and Shona 1.022. All 77 are in `score.md`.

## Limits

- **The edge glyphs need not be free.** F223, F328 and F396 find that the first glyph bends to the
  previous word. The gate's plant was also picked by the previous word, and removing it still gave
  G 2.5. So a rise in G says the variants split types more than they carry word-to-word
  information at 11,000 tokens. It does not say how a variant is chosen.
- **Types removed are not matched** (post hoc, `removed.md`). The merge removes 63% and 60% of the
  Voynich's types, against a median of 26% in the languages. Only Vietnamese loses more than 60%,
  and its G is 0.41. Over the languages, G falls as more types go (Spearman -0.46). That argues
  against type removal alone raising G, but no control removes as many Voynich types another way.
- **The languages are Bible translations.** Manuscripts with free spelling or abbreviation were not
  tested.
- **The merged Voynich still links weakly.** A's 0.152 is near the lowest language (0.148). The
  language median is 0.482.

## What the plan got wrong

The issue counted 76 languages. The set it names holds 77. The plan used 77, and the coordinator
confirmed it before any value. No other reading of the set exists, so there is no second result.

## Commands

Python 3.14 standard library, one process at `nice -n 10`, from the ledger root.

| Command | Exit codes |
|---|---|
| `scripts/t1776_run.sh gate` | seed 0: 0, seed 1: 0, `cmp`: 0 |
| `scripts/t1776_run.sh score` | seed 0: 0, seed 1: 0, `cmp`: 0 |
| `python3.14 -B -s scripts/t1776_removed.py` (post hoc) | 0 |
| `python3.14 -B -s scripts/t1776_graph.py` | 0 |

Commits: plan and scripts 3853c4c2, gate result 6cb96f1d.

## Recommended tasks

- **Does an interior merge of the same size also raise the Voynich link?** Why: types removed are
  unmatched. Accept: under the same code, a merge of non-edge glyphs that removes 60 to 65% of IT2a
  types gives G at or below 1.3 in A and B. A G above 1.3 means the edges are not special. Depends
  on: T1776.
- **Do manuscripts with free spelling also gain?** Why: the languages here have fixed spelling.
  Accept: on at least 5 unnormalized manuscript transcriptions, the same G stays at or below 1.3 in
  every one. Any above 1.3 refutes "no language". Depends on: T1776.
