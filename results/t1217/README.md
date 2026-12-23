# T1217 · Replay of T744

**Supported.** Every number in F838 and `results/t744/` reproduces. `gate.md`, `tables.md` and
`audit.md` are byte-identical to T744's. `t744.svg` differs in one footnote line, which names the host.

F838 has one wording error. It does not change a number or T744's call (see below).

[Plan](plan.md) · [Replayed files](replay/) · [Issue 820](https://github.com/nmoinvaz/voynich-log/issues/820)

## Files

| File | `cmp` with `results/t744/` |
|---|---|
| `gate.md` | identical |
| `tables.md` (6 overlap rows, 36 IT2a rows) | identical |
| `audit.md` | identical |
| `t744.svg` | line 61 only: `Apple M5, 32 GB, macOS 27.0.1` → `Apple M5 Pro, 48 GB, macOS 27.2.1` |

No file is over 100 kB, so there is no `texts.sha256`.

## Numbers in F838 and the T744 README

| Number | T744 | Replay |
|---|---:|---:|
| Gate detections of 20 (16 needed) | 13 | 13 |
| Gate expected / target / maximum | 59.758189 / 77.685646 / 270 | 59.758189 / 77.685646 / 270 |
| Gate beta | 0.404249 | 0.404249 |
| Selection: frame / identical / shared / qualified | 4119 / 1976 / 1955 / 227 | 4119 / 1976 / 1955 / 227 |
| All: pages / shared gaps | 98 / 1902 | 98 / 1902 |
| All: ZL marks of GC marks | 261 / 278 (93.88%) | 261 / 278 (93.88%) |
| All: expected joint marks (share) | 59.76 (21.50%) | 59.76 (21.50%) |
| All: mean of 10,000 exchanges | 59.77 | 59.77 |
| All: ratio, interval | 4.37, 4.10–4.70 | 4.37, 4.10–4.70 |
| A: lines, joint/GC, expected | 65, 75/79, 18.81 | 65, 75/79, 18.81 |
| A: ratio, interval | 3.99, 3.57–4.51 | 3.99, 3.57–4.51 |
| B: lines, joint/GC, expected | 160, 184/195, 40.03 | 160, 184/195, 40.03 |
| B: ratio, interval | 4.60, 4.26–5.03 | 4.60, 4.26–5.03 |
| Identical cuts: lines, joint/GC, expected | 109, 126/135, 30.41 | 109, 126/135, 30.41 |
| Identical cuts: ratio, interval | 4.14, 3.80–4.58 | 4.14, 3.80–4.58 |
| IT2a aligned lines / with both kinds of gap | 185 / 183 | 185 / 183 |
| IT2a joins, ZL-marked vs unmarked | 127/295 vs 6/1,227 | 127/295 vs 6/1,227 |
| Odds ratio, interval | 140.42, 63.62–671.83 | 140.42, 63.62–671.83 |
| IT2a joins, GC-marked vs unmarked | 112/232 vs 6/1,227 | 112/232 vs 6/1,227 |
| Odds ratio, interval | 163.94, 70.25–1,173.00 | 163.94, 70.25–1,173.00 |
| IT2a joins, doubly marked vs unmarked | 111/218 vs 6/1,210 | 111/218 vs 6/1,210 |
| Odds ratio, interval | 163.68, 69.85–1,163.96 | 163.68, 69.85–1,163.96 |
| IT2a local division, doubly marked vs unmarked | 111/218 vs 13/1,210 | 111/218 vs 13/1,210 |
| Audit: loci unique / ambiguous / unmatched | 227 / 0 / 0 | 227 / 0 / 0 |
| Audit: shared commas confirmed | 261 / 261 | 261 / 261 |
| Audit: GC2a commas confirmed | 414 / 414 | 414 / 414 |
| Audit: GC2a separators agreeing | 2,064 / 2,064 | 2,064 / 2,064 |
| `voyn_101.txt` SHA-256 | `f278a451…17ba7e` | `f278a451…17ba7e` |

The 227/183 line counts were recounted through the script's own loader. The other numbers come from
the replayed files, which match byte for byte.

## Wording error in F838

F838's evidence says "identical boundary sets on 126 of 135 lines". The 126 of 135 counts **GC2a marks,
not lines**. It is ZL's share of GC2a marks on the 109 lines whose complete boundary sets are identical.
The T744 README table has it right. A recount through the loader gives:

| Lines with identical complete boundary sets | Count |
|---|---:|
| All such lines | 109 |
| Of those, ZL and GC2a mark exactly the same gaps | 65 |
| GC2a marks on them / also marked by ZL | 135 / 126 |

Suggested wording: "on the 109 lines with identical boundary sets ZL marks 126 of 135".

## Commands and exit codes

`bash scripts/t1217_run.sh` from the worktree root, about 8 s in all. [Exit codes](replay/exit_codes.tsv).

| Step | Script and arguments | Exit | Expected |
|---|---|---:|---|
| fixture | `t744_shared.py … fixture` | 0 | 0 |
| gate | `t744_shared.py … gate` | 0 | 0 |
| score | `t744_shared.py … score` | 0 | 0 |
| source | `t744_source.py …` | 0 | 0 |
| graph | `t1217_graph.py` | 0 | 0 |
| mutate_mass | `… score --mutate=mass` | 1 | fails: `enumeration` |
| mutate_page | `… score --mutate=page` | 1 | fails: `page check` |
| mutate_tie | `… score --mutate=tie` | 1 | fails: `call boundary` |
| mutate_gate | `… score --mutate=gate` | 1 | fails: `gate changed` |
| mutate_offset | `t744_source.py … --mutate=offset` | 1 | fails: `single-byte offset` |

`…` stands for `~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl`.

## Changes and limits

- No T744 script or imported module changed since `5c175467`.
- `scripts/t1217_graph.py` is a sed copy of `t744_graph.py` that writes to `replay/`.
- Python 3.14.10 and numpy 2.5.5 through `uv`. T744's `negative-mass` venv is not on this machine.
- `voyn_101.txt` was missing here. It was fetched again from voynich.nu and matches the pinned hash.
- No solver call, and no drift value among T744's numbers.
- A replay shows the code and data give the same output. It does not test T744's method or whether
  the two readers are independent.
