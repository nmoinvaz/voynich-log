# T660 plan: gallows below gallows in GC2a

Issue #269. Fixed before any GC2a count. Manuscript statistics only.

## Question

T636 found that in B, gallows-opening lines rarely follow gallows-opening lines only because of where lines sit in their paragraphs. A's shortage inside paragraphs stands in ZL3b and IT2a. If A's shortage is in the ink, it returns in Glen Claston's GC2a.

## Method

`scripts/t660_gallows.py` imports T636's `t636_roles` (role-preserving shuffle, expectations, calibration, plant) and T637's `t637_openings` (adapter) and edits neither. GC2a is rendered to EVA with T442's stored pooled table (`results/t442/t442b_tables.json`), read by T635's loader, and handed to T636's D, pools and `calibrate` unchanged. Pool = Currier section, illustration type and paragraph role (T636's primary). Page pool is secondary and cannot change the decision. Random(636), 2,000 permutations, 20 fresh controls, as T636.

Statistic: O/E of a gallows-opening line directly below a gallows-opening line, section A and B apart, within paragraphs (lower line past its paragraph's first line) and across breaks. p is T636's lower tail, (1 + count at or below O) / 2,001.

## Controls (run before the GC2a statistic)

1. Fixtures: T636's synthetic restricted-permutation and plant fixtures, T637's GC opening fixture. Keep deliberate errors runnable (`--mutate=flag`, `--mutate=fixture`).
2. ZL3b and IT2a, each read directly and rendered through the T442 render path with an identity table. Every control row and every scored decision row must equal `results/t636/tables.md` (O, E to 3 places, O/E, p to 5 places). The two repo copies must be byte-equal to `dl/ivtff`.
3. GC adapter: T637's own controls (T442b cross-reference identity .918 over 19,719 and .914 over 18,299 tokens, T632 opening tables, T635 fixture) and its token-loss count (36,663 tokens, 685 lost) must pass.
4. On shuffled GC paragraphs, T636's plant removes half the target pairs, which is about ZL's O/E of .56 and IT2a's .60 in A. Detection means O/E < .7 and p < .01. A cell passes if at least 18/20 planted shuffles are detected and at most 1/20 unplanted ones. A GC cell that fails keeps its score withheld.

If A within or B within fails calibration in GC2a, the verdict is control-failed.

## Decision (inside paragraphs, type pool)

| GC2a | Verdict |
|---|---|
| A O/E below 1 at p < .01, and B not below 1 at p < .05 | replicates |
| A p > .05 | fails |
| otherwise | partial |

B means B inside paragraphs, as for A. B across breaks and the page pool are reported, not decisive. The same rule is applied to ZL3b and IT2a as a check and must return replicates for both.

## Run

2 processes at `nice -n 10`: `repro` (ZL3b, IT2a) and `gc` (adapter controls, then GC2a) in parallel, then `report`. `t660.md` shows ZL3b, IT2a and GC2a side by side with all control rows. numpy comes from `uv run --with numpy` on python3.14.
