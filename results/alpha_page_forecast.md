# Planted-control forecast for a between-page order test of the recipe heads (exploratory)

Command: `uv run --no-project --with numpy --with pandas --python 3.14 python -B scripts/alpha_page_forecast.py <voynich-research checkout> [ARM...]`, exit 0. Only the layout of T889's ZL3b recipe paragraphs is read: 292 heads on 25 pages, the pages' paragraph counts and which paragraphs have a second line. Every key is T889's two-unit key of a generated word: Naibbe-encoded Latin words (T889's pool and encoder), or T795's no-message generator texts. Seeds 0 to 19 per arm. No manuscript key was used.

Two statistics, both with line-2 openers as the placebo:

- **Within page**: adjacent head matches inside a page against shuffles of paragraph order within each page (5,000).
- **Between pages**: the mean chance that heads of two neighboring pages match, less its mean over all page pairs, against shuffles of page order (2,000), with D the heads' gap less the placebo's.

A reading is supported at p <= .005 and p_D <= .01, refuted at p > .05 and p_D > .05, else undecided.

| arm | within page: supported / undecided / refuted | between pages: supported / undecided / refuted | whole-section matches vs T889's expectation, mean |
|---|---|---|---|
| sorted list | 0 / 5 / 15 | **20 / 0 / 0** | 39.5 vs 17.4 |
| 75% sorted, rest random | 0 / 5 / 15 | 10 / 8 / 2 | 33.5 vs 20.5 |
| 50% sorted, rest random | 0 / 1 / 19 | 2 / 10 / 8 | 22.1 vs 17.5 |
| page habit, 30% of heads from 3 page keys | 0 / 1 / 19 | 0 / 2 / 18 | 17.9 vs 11.3 |
| page habit, 50% | 0 / 1 / 19 | 0 / 2 / 18 | 27.6 vs 8.4 |
| no-message generator (T795 texts) | 0 / 6 / 14 | 0 / 3 / 17 | 27.4 vs 16.5 |

The within-page test cannot see even a fully sorted list: a sorted list cut into pages gives each page a narrow range of keys, and shuffles inside the page keep it. The between-page test separates a sorted list from a page habit and from copying drift, but its power falls fast once part of the list is unsorted. Both page-habit arms raise T889's whole-section count as much as a 50% to 75% sorted list does, which is why T889 could not tell them apart.

The forecast built its Naibbe keys without seeding `random`, so a rerun gives slightly different counts. T1797 seeds them with `random.seed("1797")`. Its generator arm reads past the end of the texts at seeds 40 and above.
