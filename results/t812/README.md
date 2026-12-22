# T812: far-line page specificity of word slots (#415)

Exploratory. Seed 812. The filed gates decide: **A is control-failed, B is untestable.** No call was made on the manuscript. The score phase did not run.

| Group | Result | Why |
|---|---|---|
| ZL3b A | control-failed | Bible and Pliny do not lead (gate 3); end plant sign 4 of 20 (gate 1) |
| IT2a A | untestable | End plant sign 3 of 20 (gate 1); Latin leads |
| ZL3b B | untestable | Reuse plant fails (gate 2): G(far) at null 0 of 20; D inside 6 of 20 |
| IT2a B | untestable | Reuse plant fails (gate 2) 0 and 11 of 20; Bible and Pliny do not lead (gate 3) |

Tables: `tables.md`. Figure: `t812.svg`. Gate files: `gate_*_base.json`. Logs: `logs/`. Plan: `plan.md` (hash in `plan.sha256`).

## Disclosure: the observed D was seen

A pilot before the plan was frozen (seed 8120, 20 bases, ZL3b base) printed the observed D, and so did a count script. Values, exploratory only, not a call:

| Language | Observed D | D_all matched | D_all full | Shuffle 5th-95th (20 bases) | Euler D (10 redraws) |
|---|---:|---:|---:|---|---|
| A | .084 | .182 | .156 | .151 to .265 | .081 to .168 |
| B | .154 | .144 | .123 | .183 to .226 | .142 to .176 |

Both lie below the shuffle band. Read with the gate failures, they say nothing about the manuscript. The coordinator ruled that the pilot's gate outcome decides, and the formal 200-base run confirms it.

## Design lessons

1. **Smoothing bias.** The weight-10 page prior makes every gain negative and puts the shuffle null of D near +.20, not 0. A raw sign test of D (end plant D > 0, open plant D < 0) passes in A (20 of 20 and 13 to 15 of 20) while the sign against the null median fails (3 to 4 of 20). Latin pours also fail the raw D < 0 test in all four cells (`raw_lead` False). Bars must be set against the null from the start, and the filed text said "bar" without saying so.
2. **The Euler null reproduces D.** A redraw keeps each page's word multiset, so the far-line statistic barely moves (Euler D mean .139 to .156 against observed .084 and .154 in the pilot). It cannot serve as a bar for a page effect. It only shows the statistic is carried by the page's word multiset and not by order.
3. **Gate 2's reuse plant cannot pass as filed.** Copying a word from the last 3 lines raises the page's repeat concentration, which is a page effect, so G(far) leaves the null (0 of 20 in all four cells). A pilot pairing each plant with its own Euler redraw (B, seed 8120) found the plant's G(far) below the redraw (dG -.18 first two, -.11 last two): near copies leave the far set and the redraw spreads them across the page. So the far set is not inflated by near reuse. The gate as filed cannot show that. A paired, one-sided gate could. Not applied here, since the observed D was already seen.
4. **Pilot rule.** A pilot runs plants and controls only, never the observed statistic.

## Other notes

- A has 99 pages with 9 or more P lines and 6,559 (ZL3b) and 6,655 (IT2a) tokens of 4+ units; 2,705 and 2,764 have a far set of 20 words. B has 78 pages.
- The end plant raises G(last two) above the bar in every cell (20 of 20). In A its effect on D is small against the null spread (D_past_bar 0 of 20).
- Euler bases were run as a reference only. The Latin pours are not tied to the manuscript's own topic structure, so gate 3 is a weak test of direction in A, where each poured page holds about 66 tokens.
