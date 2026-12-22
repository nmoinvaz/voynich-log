# T762 · Do the page-head results change with heads read as written?

**No verdict changes.** T413d, T418a, T418b and T418f give the same calls
when every word of every line is read as written. The numbers move in the
third decimal of the p/f shares.

[Rows to correct](rows.md) · [Every number side by side](compare.md) ·
[Plan](plan.md) · [Checks](check.md)

| Finding | Task | Verdict, logged | As written |
|---|---|---|---|
| F440 | T413d | supported | supported |
| F448 | T418a | undecided | undecided |
| F449 | T418b | undecided | undecided |
| F450 | T418f | refuted | refuted |

## Reproduction first

The five unpatched scripts, T413d2 included, rewrote their logged files byte
for byte, controls included.

## Key numbers

ZL / IT2a unless noted.

| Number | Logged | As written |
|---|---|---|
| T413d A: page head vs later p/f | .064/.044, .064/.044 | .063/.043, .064/.043 |
| T413d A: p | .0002 / .0002 | .0002 / .0002 |
| T413d B: page head vs later p/f | .058/.042, .061/.041 | .058/.041, .060/.041 |
| T413d B: p | .0036 / .0010 | .0042 / .0014 |
| T413d B: word length p | .060 / .108 | .024 / .105 |
| T418a A: recto minus verso | -.0008 / -.0003 | -.0011 / -.0002 |
| T418a A: CI upper (bar .011) | .0155 / .0149 | .0148 / .0151 |
| T418a B: recto minus verso, p | +.0122 .057 / +.0142 .037 | +.0126 .052 / +.0143 .036 |
| T418b A: heterogeneity p | .18 / .19 | .16 / .18 |
| T418b B: heterogeneity p | .44 / .49 | .40 / .50 |
| T418b recipes: p | .34 / .22 | .38 / .22 |
| T418b herbal-only plant (bar 10) | 10/20 | 10/20 |
| T418f B: recto minus verso, p | -.0019 .62 / -.0010 .57 | -.0023 .64 / -.0010 .57 |

## What was read differently

T328's loader keeps words made of `a`–`z`. That is the project's choice for
word statistics since F152. On head lines it also removes the head word
itself.

| | ZL | IT2a |
|---|---:|---:|
| Paragraph heads (`<%>`) | 709 | 744 |
| Heads whose first word the loader drops | 28 | 3 |
| Words on head lines, logged | 6648 | 6830 |
| Words on head lines, as written | 6740 | 6850 |

T760 reported 23 ZL heads. That counted rare-glyph codes only; five more
drop for `?` or an apostrophe.

## Other readings

- **Rare-glyph words only** (`?` and apostrophe words still dropped): same
  verdicts.
- **Ornate gallows codes counted as p/f**: same verdicts. T418b's A
  heterogeneity p in ZL falls to .056, near the rule's .05.

Both are columns in [compare.md](compare.md).

## Limits

- A rare-glyph code is not p or f in the primary reading. Which gallows each
  ornate code stands for was not judged.
- The Latin controls are poured into the loaded lines. More words shift which
  Latin words land where, so control numbers move as well.
- T413f (F442) and T422c (F480) read the same heads and were not in scope.

## Method

The original scripts run unedited. `t762_rerun.py` swaps
`t328_gap_junction.lines` in memory for a copy with another word filter.
With the logged filter the copy returns T328's lines exactly. The first word
of every `<%>` line matches T760's reader.

## Reproduction

From the worktree root:

```sh
scripts/t762_run.sh check | diff -u results/t762/check.md -
for r in unpatched logged rare written written-pf; do
  scripts/t762_run.sh $r results/t762/$r
done
python3 -I -B scripts/t762_compare.py | diff -u results/t762/compare.md -
```

The loop rewrites the outputs in place; `git status` then shows no change.
