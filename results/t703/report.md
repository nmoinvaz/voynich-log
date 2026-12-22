# T703 · Does the margin habit replicate on fresh seeds and fit A too?

**B replicates. A is undecided**, under the [rules](plan.md). On fresh seeds the B scribe at p 1 gives D -.286
(ZL B -.245, band -.294 to -.196) and keeps all 12 fitted traits. In A, p 1 brings D from +.251 to +.083, inside
the band (-.089 to +.111), but line reset and near-repeat each fall one seed short of "kept". A's long last word
comes from run-together words, which the habit does not touch.

![D per seed and arm against ZL](t703.svg)

[All tables](tables.md) · [Controls](controls.md) · [Plan](plan.md)

## D per seed and arm

D is a continuing line's last word minus the mean of its other words, in word-length SDs.

| B, seeds | 985 | 986 | 987 | 988 | 989 | Median | In band |
|---|---:|---:|---:|---:|---:|---:|---|
| p 0 | -0.073 | -0.038 | -0.044 | -0.062 | -0.105 | -0.062 | no |
| p 1 | -0.259 | -0.352 | -0.308 | -0.271 | -0.286 | -0.286 | yes |

| A, seeds | 980 | 981 | 982 | 983 | 984 | Median | In band |
|---|---:|---:|---:|---:|---:|---:|---|
| p 0 (T595) | +0.251 | +0.213 | +0.280 | +0.226 | +0.281 | +0.251 | no |
| p .5 | +0.144 | +0.147 | +0.201 | +0.068 | +0.203 | +0.147 | no |
| p 1 | +0.116 | +0.007 | +0.083 | +0.051 | +0.094 | +0.083 | yes |

The B median is .008 inside the band's far edge. Three seeds are in the band; 986 and 987 are past that edge.

## The 12 fitted traits

Seeds, of five, on which each trait is in its Voynich band.

| Trait | B p 0 | B p 1 | A p 0 | A p .5 | A p 1 |
|---|---:|---:|---:|---:|---:|
| Edge MI excess | 5 | 5 | 5 | 5 | 5 |
| R (edge / within-word) | 5 | 5 | 4 | 5 | 4 |
| Line reset (across / within) | 5 | 5 | 4 | 5 | **3, neither** |
| Word-pair MI excess | 4 | 5 | 5 | 5 | 5 |
| Near-repeat excess | 5 | 5 | 2 | **1, neither** | **1, neither** |
| Types with a one-edit neighbor | 5 | 5 | 5 | 5 | 5 |
| Halves MI / entropy | 2 | 2 | 2 | **0, lost** | 2 |
| Vocabulary drift | 5 | 5 | 5 | 5 | 5 |
| Types per 10k tokens | 5 | 5 | 5 | 5 | 5 |
| End lock MF | 5 | 5 | 5 | 5 | 5 |
| Word-length CV | 5 | 5 | 5 | 5 | 5 |
| Last-sign share R_last | 5 | 5 | 5 | 5 | 5 |

A at p 1 loses no trait, but the plan asks for all 12 to read kept. Under a looser "none lost" rule A would fit.
The registered verdict stands.

The habit raises line reset in A, from a median .033 to .143 (Voynich .005). The band ends at .155.

## Where A's long last word comes from

Means over the five seeds. Lines are those T667 keeps. Contribution is share times mean D.

| A at p 0: how the continuing line ended | Share | Mean D | Contribution |
|---|---:|---:|---:|
| A run-together word had passed the margin | 8.4% | +2.572 | +0.216 |
| Room left, last word run together | 6.2% | +2.479 | +0.153 |
| Room left, last word one unit | 85.4% | -0.139 | -0.119 |
| All overrun breaks | 100% | +0.250 | +0.250 |

Paragraph-final lines, which end because the paragraph does, read +.102.

- **All of the excess is run-together words.** A line ending in a single unit ends short (-.139).
- The filler writes a run-together word without testing the room. When it passes the margin, the line must
  end there, so these long words collect at line ends.
- The join rate is .08, and 14.6% of continuing lines end in a run-together word.

| A: contribution to D | p 0 | p .5 | p 1 |
|---|---:|---:|---:|
| Run-together last words | +0.369 | +0.368 | +0.355 |
| One-unit last words | -0.119 | -0.215 | -0.285 |
| Total | +0.250 | +0.153 | +0.070 |

So A's D at p 1 lands in the band because two effects cancel. The habit leaves the long joined words where they
are and shortens the other endings.

## Beside

| Text | Paragraph-final D | First-word D |
|---|---:|---:|
| ZL B | +0.265 | +0.148 |
| B p 0 | -0.102 | +0.033 |
| B p 1 | -0.107 | +0.019 |
| ZL A | +0.465 | +0.181 |
| A p 0 | +0.093 | -0.188 |
| A p .5 | +0.061 | -0.159 |
| A p 1 | +0.063 | -0.136 |

At p 1 a narrow spelling fits about one time in five in both sections, and about 20% of continuing lines end in a
respelled word. No arm comes near the Voynich on paragraph ends or first words.

## What this shows and does not

- The B result is not a product of the first five seeds. It is still one habit in one model, at its strongest
  setting, and its direction was built in.
- It does not show that A's scribe had the habit or lacked it. A's D depends on how the model joins words, and
  that rule ignores the margin. A scribe who sees the room left might not join past it.
- The split describes where the long words sit. It does not test a changed join rule.

## Controls

A at p 0 equals T595's five A texts byte for byte, with T695's D and `runs_A.json`'s trait values. The runner
reproduces T699's B records at seed 980, p 0 and p 1. ZL gives B -.245 and A +.011. The split's lines are
T667's lines and its groups add up to D. Every text reads back. Details: [controls.md](controls.md).

Not in the plan: A p 1 seed 982 was generated twice, with identical hashes and record.

## Reproduce

Texts are not committed. Each record in `runs/` holds their sha256.

```
PYTHONHASHSEED=0 uv run --no-project --python 3.14 --with numpy==2.3.5 python -P -s -B \
  scripts/t703_run.py REPO BIBLES WORK DL OUTDIR SLOTDL A|B P SEED    # P 0, .5, 1
python scripts/t703_controls.py REPO BIBLES WORK DL                   # after A p 0 and B seed 980
python scripts/t703_report.py REPO BIBLES WORK DL
```
