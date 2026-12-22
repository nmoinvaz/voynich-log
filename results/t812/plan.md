# T812: far-line page specificity of word slots (issue #415, exploratory, Random(812))

Frozen before the formal gate run. Phase `gate` computes plants, controls and null bars only. It never computes the observed D. Phase `score` refuses unless `plan.sha256` matches this file.

## Rule as filed (issue #415, with the coordinator's changes: renamed calls, gate 3 = Latin pours only, 200 null bases)

- Units: ZL3b-n and IT2a-n paragraph pages, A (114) and B (82); Latin Bible, Pliny poured into the same layouts; Timm beside, no gate.
- Slots: first two glyphs, last two glyphs, the rest; words of 4+ glyph units (`cth|ckh|cph|cfh|ch|sh|[a-z]`).
- Far-line gain G(slot): mean log2 loss of the slot value under the section's counts (leave-page-out, within quire group) minus the loss under the section plus the page's lines at least 8 lines away (leave-line-out, add-half smoothing on the section, weight 10 on the page counts). D = G(last two) - G(first two). Page bootstrap 2,000 draws. D_all: same tokens, other lines cut to the far set's word count.
- Fills approved by the coordinator: pages need 9+ P lines; a token needs a far set of 20+ words of 4+ units; D_all amount-matched; both sides of D on the same tokens. If A's plants fail, A is untestable and B stays exploratory.
- Nulls: 200 bases each: tokens shuffled among pages of one quire group (page sizes kept); each page redrawn as a random Eulerian trail (T790).
- Gates: (1) hidden-topic plant (6 topics, 5 endings or openings each, rate .10): G of the planted slot above the shuffle bar and D with the planted sign, 16 of 20, both plants. (2) Reuse plant (copy a word from the last 3 lines at .15): G(far) at the null, D inside the bar, 16 of 20. (3) Latin Bible and Pliny pours show D < 0.
- Calls: endings page-specific (D above bar), openings page-specific (D below bar), neither, near-line only, control-failed, untestable.

## How the bars are coded (as run in the pilot)

- Bar = 5th and 95th percentile of D over the 200 shuffle bases (D_lo, D_hi); G bar = 95th percentile of G. "Planted sign" is measured against the shuffle median of D. The gate file also holds the raw-sign counts (D > 0, D < 0).
- Euler bases are reported as a reference only. The gate does not use them as a bar.

## Disclosure

A seed-8120 pilot with 20 bases on ZL3b ran before this plan and also printed the observed D (A .084, B .154). Per the coordinator, the pilot's gate outcome decides the result: A control-failed, B untestable. The score phase is not run. Exploratory.
