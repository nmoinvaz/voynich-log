# T712 plan: does the opening tie change through a hand's quires?

Written and committed with the power gate, before any observed seven-pair count by quire. The only
counts looked at so far are paragraph and line totals per group (to size the groups), and none
of them is a seven-pair count.

## Question

T668 and T701 found the seven opening pairs hold in each hand and each section. If the habit formed
or faded while a scribe worked, its strength would change through the quires he wrote. If it
belongs to the system from the start, it stays level.

## Groups

Each quire within hand 1's herbal pages ($I = H, as T701), and within hand 2's and hand 3's pages
(every section). Hand is the reading's own $H header (T668's loader). Quire is ZL3b's $Q (t459
`page_info`), also for IT2a. A group needs at least 20 paragraphs (and 50 lines, T668's floor).
Groups below that are listed and not gated.

| Hand | Quires with at least 20 paragraphs (ZL3b) |
|---|---|
| 1 | A, B, C, D, F, G (E has 15) |
| 2 | M, N |
| 3 | T |

IT2a differs only in hand 1's F (24 paragraphs) and E (15).

## Statistic

T668's, unchanged: the total of the seven pairs (y>o, y>d, o>q, d>q, s>q, q>ch, q>sh) between
adjacent lines within paragraphs, first, second and last lines fixed. Its expectation is T658's
exact value, and a 10,000-shuffle null (middle lines shuffled, T643's `shuffled`) gives p,
`Random(712)`. O/E is the total over the exact expectation.

## Power gate (committed before any observed count)

Per group, as T668 and T701: plant the seven pairs at the pooled T658 ratio (647 over its exact
ZL expectation, about 1.37) into 20 fresh shuffles, using T668's `gate_group` with its cut set to
p < .05 as the issue states (T668 and T701 used .01). A group detected in fewer than 16 of 20 is
untestable. A group's false positives among 20 unplanted shuffles are listed beside.

## Trend and heterogeneity, per hand with at least 4 testable quires

- Trend: Spearman rho (average ranks) between quire order and log O/E over the hand's testable quires,
  with a quire bootstrap (quires resampled with replacement, 2,000 draws, draws with a constant
  column dropped, 2.5 and 97.5 percentiles, `Random(712)`). Quire order is Davis's quire number (the
  $Q letter, A = 1 to T = 20). Folio order (position of the quire's first page in ZL3b) is run
  beside and has the same sign for hand 1 if the two orders agree.
- Heterogeneity: H = sum over testable quires of (O_q - r E_q)^2 / s_q^2 with r = (sum O)/(sum E)
  and s_q^2 the variance of quire q's shuffle null. Its p is the share of 10,000 simulated H at least
  as large, where each simulated total is r E_q + (N_q - E_q) with N_q drawn from the quire's own
  independent shuffle null (`Random(712 * 1000 + hand * 100 + index)`) and r re-estimated per draw.
  This asks whether the quires' totals spread more than shuffle noise about a common ratio.
- Call per hand: **drift** if rho's interval excludes 0; **level** if it includes 0 and the
  heterogeneity p is above .2; else **mixed**. **Untestable** if no hand has 4 testable quires
  (the call per hand is then not made; the heterogeneity test still runs beside for any hand with
  2 or 3 testable quires).

## Beside

- O/E and the raw seven-pair share with the expected share per quire (as T707), both orders.
- O/E per pair per quire.
- What the test could see: 40 draws per scenario of a shift model for hand 1, each quire's total
  drawn from its own shuffle null plus a planted excess, either a ramp from ratio 1.00 to 1.74 across
  the quires or 1.37 in every quire. Drift calls and heterogeneity p < .05 are counted. This
  is not a gate.

## Fixture

T668's fixture, a grouping toy (hand 1 limited to $I = H, hands 2 and 3 all sections, other hands
and unset hands dropped), folio order, quire numbers, Spearman (a perfect reversal, ties, ranks not
values, a constant column), a monotone trend with an interval above 0 and a flat one that includes
it, the heterogeneity statistic on known totals, the simulated test on equal and unequal totals,
and `gate_group` on a toy group. `--mutate=order` (reversed quire numbers), `--mutate=rho` (raw
values for ranks), `--mutate=hands` and `--mutate=plant` each fail it.

## Run

`scripts/t712_run.sh gate`, then `score`, then `report`. Up to 4 processes at nice 10.
