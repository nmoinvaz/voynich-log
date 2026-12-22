# T711 · Uncertain spaces after line-initial y or t

**Mixed.** Only GC2a clears the one-sided significance threshold for y
and t pooled. Both page intervals include equal odds. The readings agree
closely on the point estimate for y alone. Each has just one informative
page for t alone. Neither reading measures the size of an ink gap directly.

| Reading | Initial | Marked first | Marked internal | Informative pages | Adjusted OR | 95% page interval | Upper p |
|---|---|---:|---:|---:|---:|---|---:|
| ZL3b | y or t | 20/248 | 28/536 | 34 | 1.318 | 0.660–2.561 | .2273 |
| GC2a | y or t | 21/227 | 20/528 | 32 | 1.944 | 0.891–4.403 | .0365 |
| ZL3b | y | 20/170 | 25/357 | 28 | 1.359 | 0.609–3.090 | .2324 |
| GC2a | y | 20/156 | 17/341 | 20 | 1.350 | 0.529–3.670 | .2750 |

![Page-adjusted odds of an uncertain join after the first glyph](t711.svg)

## Why pooling matters

A page informs the Mantel–Haenszel estimate only when it contains both
locations and both outcomes. Pooling can bring in pages where the opening
and internal tokens start with different glyphs. The pooled contrast
therefore cannot isolate an effect of t. The separate t estimates are
zero in ZL and infinite in GC, each based on a single informative page.
The test also cannot establish that the readers differ from one another.

The rule needs both readings above one with upper p below .05 for a gap.
The no-gap rule needs both intervals to include one and both estimates
below 1.5. GC exceeds that upper bound. A one-sided exchange test with
margins fixed and a two-sided page interval need not give the same answer.

See [all glyphs and both gap positions](tables.md). An em dash means
there was no informative stratum. The omitted column counts bootstrap
draws without an informative page. Zero and infinite estimates survive
when only one cross-product vanishes. After the second glyph of y or t
there are too few informative pages for a useful comparison.

## Units and controls

The [plan](plan.md) records a clarification to the issue. IVTFF commas
already split tokens in the earlier readers. We joined comma-linked pieces
after selecting [T704 variant ii](../t704/tables.md) and retained a flag at
each join. Each piece keeps its EVA glyph boundaries. A drawing gap or
period separates groups. A group with unreadable material contributes no
observation. The last slot stays out, and a missing first slot is never
replaced by an internal word. These are later continuing paragraph lines.

Both [power checks](gate.md) passed before observation at `ef8b7d13`.
Each detected all twenty plants near OR 2 with no unplanted calls. The
plant swaps outcomes within a page to the nearer side of the first crossing.
This checks a prescribed effect. It cannot guarantee detection at smaller
odds. The gate used only the exposure and outcome margins.

Use [T680's](../t680/README.md) odds and inclusive upper-tail calculation.
Uniformly exchanging marks within pages gives a hypergeometric overlap
with the first slots. Use 10,000 exchanges. The 95% page intervals use
2,000 independent whole-page resamples, retaining the multiplicity of
each page. They describe page variation and omit uncertainty in the
transcription or grouping.

## Reproduction

From the worktree root with the T704 sources and NumPy, run

```sh
run_gaps() {
    nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t711_gaps.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_gaps fixture
run_gaps gate | diff -u results/t711/gate.md -
run_gaps score | diff -u results/t711/tables.md -
nice -n 10 python3 -I -B scripts/t711_graph.py
```

A second score reproduced every row byte for byte. The code also verifies
the T680 paragraph separator inventories, T704 line identities, the exact
exchange law on a toy and every observed page table by direct counting.
The first toy endpoint check used exact floating-point equality. The known
odds of six returned 5.999999999999999, so the fixture uses a relative
tolerance of 1e-14. No manuscript cutoff changed.

| Option for `run_gaps fixture` | Error caught |
|---|---|
| `--mutate=join` | Lost uncertain join |
| `--mutate=last` | Last token admitted |
| `--mutate=exchange` | Missing exchange outcome |
| `--mutate=plant` | Wrong crossing endpoint |
| `--mutate=ci` | Altered constant-page odds |
