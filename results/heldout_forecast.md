# Planted-control forecast for the held-out score (exploratory): control failed

Command: `python3.14 -B -s scripts/heldout_forecast.py`. Targets are the copying scribe of `scripts/copyjunction.py` writing from a real section's pages at a known junction strength (beta, c 1). Candidates at beta 0, 1 and 2 read only the target's odd pages (layout, 147 commonest words, junction counts). Each is scored on the target's even pages by a glyph 4-gram Kneser-Ney model trained on its text, less the same model trained on the odd pages (`scripts/heldout.py`). Seeds 11 to 15 per candidate. No manuscript page was scored.

| section, target beta, seed | gap b0 | gap b1 | gap b2 | picked |
|---|---:|---:|---:|---|
| B, 0, 97 | +1.0197 | +0.8297 | +0.8282 | 2 (wrong) |
| B, 0, 98 | +1.0362 | +0.8417 | +0.8812 | 1 (wrong) |
| B, 0, 99 | +1.0370 | +0.8537 | +0.8348 | 2 (wrong) |
| B, 0, 100 | +1.0916 | +0.9082 | +0.9160 | 1 (wrong) |
| B, 0, 101 | +1.0305 | +0.8732 | +0.8953 | 1 (wrong) |
| B, 1, 97 | +1.2661 | +0.8148 | +0.8657 | 1 (right) |
| B, 1, 98 | +1.3036 | +0.8835 | +0.8389 | 2 (wrong) |
| B, 1, 99 | +1.3092 | +0.9207 | +0.9231 | 1 (right) |
| B, 1, 100 | +1.2967 | +0.8629 | +0.8540 | 2 (wrong) |
| B, 1, 101 | +1.2068 | +0.7697 | +0.8078 | 1 (right) |
| B, 2, 97 | +1.5908 | +1.0379 | +1.0766 | 1 (wrong) |
| B, 2, 98 | +1.3370 | +0.8368 | +0.8476 | 1 (wrong) |
| B, 2, 99 | +1.4992 | +0.9609 | +0.9942 | 1 (wrong) |
| B, 2, 100 | +1.5670 | +1.0182 | +1.0138 | 2 (right) |
| B, 2, 101 | +1.5333 | +0.9751 | +0.9921 | 1 (wrong) |
| A, 0, 97 | +1.0614 | +0.9348 | +0.9140 | 2 (wrong) |
| A, 0, 98 | +1.0628 | +0.8537 | +0.8981 | 1 (wrong) |
| A, 0, 99 | +1.1268 | +1.0141 | +1.0119 | 2 (wrong) |
| A, 0, 100 | +1.0134 | +0.8893 | +0.8593 | 2 (wrong) |
| A, 0, 101 | +1.1072 | +0.8985 | +0.9601 | 1 (wrong) |

The true beta was picked in 4 of 20 targets. The run stopped at section A, beta 1, on a zero probability: a discount of 0 when an order had no count-1 n-grams. The discount is now clamped to .1 to .9.

Every candidate trails its target by about 1 bit per symbol, beta 0 most. A higher beta copies the odd pages' junction counts straight into the candidate's text, so the score rewards whichever candidate takes in more of the odd pages, whatever the true beta. The copying scribe fed its own output's commonest words writes text far from that output, so it is not a fixed point of its own fitting. A held-out score cannot rank these scribes until each is refit so its output matches the pages it reads. No manuscript task was filed.
