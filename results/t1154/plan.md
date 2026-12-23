# T1154: independent rebuild of T465's quire, sheet and hand map

Written before the data run. Layout only. Python standard library only. No bigram, control, pool or
manuscript score. No draws. Nothing here decodes the manuscript.

Disclosure: before writing this plan the runner had read the ZL3b headers of f25, f57, f58, f65, f66
and f93-f96, the first 140 lines of `results/t465/layout.json`, T465's plan.md and the T1147 README.
No count below was computed before the gate ran.

## Hypothesis

T465's layout follows from the ZL3b page headers when rebuilt by a reader who did not write T465 or
T459. The layout is 82 raw panels and 80 retained, by quire D, E, F, G, H, Q: 16, 16, 16, 16, 6, 10;
4, 4, 4, 4, 2, 2 sheets (20); hand strings in increasing lower-leaf order 1211, 2211, 5121, 1211, 53,
13; 4, 6, 12, 4, 2, 2 distinct within-quire allocations, 4,608 pooled. F562 stays control-failed.

A 15th-century scribe or binder physically assigns whole sheets (bifolia) to a writer. If so, the
header hand tag is constant over the two leaves of a sheet and a sheet's mirror leaf follows from the
quire bounds alone.

## Rule (fixed before running)

1. Parse `DATA/ivtff/ZL3b-n.txt` with a fresh reader: header `<fN[rv]k> <! $Q= $H= $L= $I= ...>` and
   locus `<fN[rv]k.n,<mark><type>...>`. Locus type is the letter after the mark. Text-eligible
   (retained) panel = at least one locus of type P. Raw = every header.
2. Quire bounds: lo, hi = min and max leaf number over all headers with the quire's `$Q`, eligible or
   not. Sheet = leaf pair (f, lo+hi-f), for every nominal position, including positions with no
   header. A foldout panel (`f95r1`, ...) keeps the leaf number of its folio.
3. Report raw headers and text-eligible panels separately. A missing `$L` is unknown. It is never
   filled from `$H`. A missing `$H` is unknown.
4. Sheet hand = modal `$H` over retained panels. Disagreement flag = more than one `$H` among retained
   panels. A tie is an error. Hand string = modal hands in increasing lower-leaf order over sheets
   that have retained panels.
5. Allocations = distinct permutations of the hand string, enumerated and compared with the
   multinomial n!/prod(c!). Pooled = product.
6. For each quire, partition the retained panels carrying both `$H` and `$L` by H and by L. They agree
   if the two partitions are identical. No premise that a hand has one language across quires.
7. Compare every stored pair in T465 `layout.json` (leaves, page set, hand, disagreement flag,
   section set, language set, per-quire relabelings), exactly. Compare the rebuilt sheet set with the
   stored one. Read the stored `t465.json` control flag for F562; it is not recomputed.

## Targets (each a row in checks.csv)

| Id | Target |
|---|---|
| T01-T03 | 82 raw, 80 retained; retained by quire 16, 16, 16, 16, 6, 10 |
| T06 | 4, 4, 4, 4, 2, 2 retained sheets, 20 total |
| T07 | hand strings 1211, 2211, 5121, 1211, 53, 13 |
| T08-T09 | allocations 4, 6, 12, 4, 2, 2, enumerated equal to multinomial; pooled 4,608 |
| T10 | 20 of 20 retained sheets single-hand |
| T11-T12 | before filtering only the f57/f66 sheet is mixed; f57v is H=1 and excluded; f57r, f66r, f66v are H=5 |
| T13 | f58r and f58v are H=3, L=A |
| T14 | f65r and f65v lack L; f65r excluded, f65v retained |
| T15-T16 | quire Q hand 3 is B on every hand-3 panel; f95 has four panels on sheet 94/95 |
| T17 | H and L partitions agree in 5 of 6 quires; F (hands 2 and 5, both B) is the exception |
| T19 | stored F562 control flag is false |
| L* / P* | every stored pair in layout.json matches |

## Decision

- Supported: every target matches.
- Refuted: any target misses. The report gives the example (file:line).
- Undecided: blocked (file unreadable, header regex misses headers).
- A step the rule leaves unstated is a plan defect. Where it matters, take the reviewed code's
  convention after the recount and list it in the unstated-steps table. Both readings are reported if
  they give different numbers. A plan defect is not a failing check.

## Gate (run before the data; synthetic fixtures only)

`scripts/t1154_gate.py` builds a synthetic file and requires: a missing middle pair; a foldout on one
leaf; a non-P discordant face (raw mixed, retained single); an absent L kept unknown; the same hand
with two languages in two quires; bounds from all headers; enumeration equal to multinomial on eight
strings; and four mutations (off-by-one mirror, all headers eligible, L filled from H, bounds from
retained only) each caught by at least one case. Output `gate.log`; hashes in `gate_hash.txt`.

## Commands

    cd ~/v/vr
    nice -n 10 python3 -I -B -u ~/w757/scripts/t1154_gate.py ~/w757/results/t1154
    nice -n 10 python3 -I -B -u ~/w757/scripts/t1154_layout.py ~/w757/dl/ivtff/ZL3b-n.txt ~/w757/results/t465/layout.json ~/w757/results/t1154

No solver is used. No Monte Carlo draws. The scripts need no repo or Bible paths.

## Mechanism

A sheet is the unit a scribe ruled and wrote and a binder folded. The mirror leaf is arithmetic on the
quire bounds, so the map is derivable from headers alone and checks nothing about who wrote.
