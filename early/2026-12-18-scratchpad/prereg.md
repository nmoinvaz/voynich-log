## T385 pre-registration (rules fixed before any outcome statistic is computed)

Data: ZL3b-n (primary) and IT2a-n, paragraph loci only unless stated. Sections from page headers. Recipe text = S pages in Currier B (285 paragraphs, 10,820 tokens in ZL). Herbal B (H-B, 3,447 tokens) and bath B (B-B, 6,226) are the same-language comparisons. Premise counts only were looked at so far. Prior art: Pelling (2006) wondered whether `ain` variants encipher numerals; label-in-text searches exist (Stolfi's notes, T088 here). The specific traces below are not claimed as new ideas.

### a. Recipe-list rhythm with i-stroke counts (habit 2)

**a1 Separator.** Candidates: types of <= 3 glyphs with >= 40 tokens in the section, plus one pooled class (all words of <= 2 glyphs, a separator written with homophones). Words are numbered through the paragraph. Gaps are taken between successive occurrences inside a paragraph. Null: words shuffled within paragraph, 500 times. A unit is list-like if gap CV z <= -3 (more regular than chance), gap-1 share <= null mean, and share of gaps 2-5 z >= +3.
- Rule: supported if >= 1 unit is list-like in S-B in both transcriptions. Refuted if none in either. Else undecided. H-B and B-B rows are exploratory.
- Positive control: S-B with a list planted in half the paragraphs (the commonest <= 2-glyph S-B type inserted after every 2 or 3 words over the first 60% of the paragraph). It must flag that type. A 25% plant is reported for power.
- Negative control: Latin Bible poured into S-B's paragraph and line sizes must flag nothing. Apicius poured the same way is an exploratory row.

**a2 i-runs as counts.** i-words end in a run of k >= 1 `i` plus one final glyph. Stem = glyphs before the run; k capped at 3.
- Dependence = MI(stem; k | final) minus its mean when k is shuffled within final-glyph classes (500 times), over H(k | final). Stems with < 3 i-tokens are pooled.
- Variety = H(k | final) in bits.
- S-B i-tokens are subsampled to H-B's count (200 draws, medians).
- Rule: count-like if S-B dependence <= 0.5 x H-B's and S-B variety >= H-B's + 0.10 bits, in both transcriptions. Refuted if S-B dependence >= 0.8 x H-B's, or the variety gain is < 0.03 bits, in both. Else undecided.
- Positive control: in S-B, 30% of i-tokens get k redrawn regardless of stem (1/2/3 at .4/.4/.2). It must come out count-like.
- Negative control: S-B split by alternate pages, one half standing in for recipes and the other for herbal. It must not come out count-like.

**a3 Counts next to the separator.** Measure how often the word right after the unit is an i-word, as O/E against within-line shuffles (500), in S-B vs H-B.
- Rule: supported if S-B O/E >= 1.3 with p < .01 and above H-B's.
- The unit is the a1-flagged one if a1 flags any. If not, a3 runs on the pooled <= 2-glyph class and is labeled exploratory.

### b. Jar labels named again in recipes (habit 3)

Labels are the label words on pharma pages ($I=P, loci Lc and Lf; 241 tokens, 226 types). "Rest" means all paragraphs except S-B, H-B and the pharma pages. Only label types with >= 1 token in the rest are eligible, so presence in the targets is not selected by construction.
- d = share of eligible label types present in an S-B sample of H-B's size (paragraphs drawn at random, 200 draws, mean), minus the share present in H-B.
- Baseline: 2,000 sets of non-label paragraph types matched by rest count (1, 2-3, 4-9, 10-29, 30+) x glyph length (<= 3, 4, 5, 6, 7+). Effect = d_label - median d_baseline; p = share of baseline sets with d >= d_label.
- Rule: supported if effect >= +10 points with p < .01 in both transcriptions and the negative control does not reach the same bar. Refuted if effect < +3 points or p >= .2 in both. Else undecided.
- Positive control: each eligible label type is inserted once into a random S-B paragraph with probability .5 (half the jars named once more). It must come out supported.
- Negative control: the competing mechanism is pharma pages sharing topic words with the recipes. Pseudo-labels are non-label types from the pharma pages' own paragraphs, matched to the labels' bands, run through the same rule. If they reach the bar, the general baseline is confounded and the label result is read against them (exploratory).
- Exploratory row: S-B vs B-B.

### c. B one-offs as code names or nulls (habit 6)

Tokens are mid-line B hapax tokens scored as in T337 E1 / T338 (left unlinked + bridge linked + right unlinked). High = top 20%, low = bottom 50%.
- Per-page counts are compared with an even rate per word (the page's mid-line token count): X/df = chi-square / (pages - 1).
- Delta = X/df(high) - X/df(low), with low subsampled to high's size (200 draws, mean).
- Null: high/low labels permuted among the hapax tokens, 2,000 times.
- Rule: name-like if Delta > 0 with one-sided p < .01. Null-like if Delta < 0 with p < .01. Else undecided (high-scoring one-offs spread like ordinary rare words). Both transcriptions.
- Controls: 1% of B tokens are planted as unique gibberish insertions (T338 style), then everything is rescored. (i) Null control: insertions at random in-line gaps on all B pages; must come out null-like. (ii) Name control: the same number inserted only on a random 20% of B pages; must come out name-like.
- Exploratory: the same Delta by section ($I) and by position in the line.

If a control fails, that is reported before the Voynich score, and nothing is retuned silently.
