## T442a: coverage and independence of candidate transcriptions

Counts over paragraph loci (P types) unless stated. A / B: pages and tokens by the page header's Currier language. Tokens are split at '.', ',' and drawing gaps, in each file's own alphabet.

| File | Pages | Loci | P loci | P pages | P tokens | A pages / tokens | B pages / tokens | No $L | Gap marks (lines) | Para starts / ends | Uncertain spaces | '?' units | High-ascii units |
|---|---:|---:|---:|---:|---:|---|---|---|---|---|---:|---:|---:|
| ZL3b-n.txt | 226 | 5,225 | 4,119 | 206 | 35,036 | 114 / 11,337 | 82 / 23,149 | 10 / 550 | 752 (616) | 740 / 736 | 2,460 | 130 | 124 |
| IT2a-n.txt | 225 | 5,215 | 4,118 | 206 | 34,491 | 114 / 11,133 | 82 / 22,823 | 10 / 535 | 779 (636) | 774 / 772 | 0 | 129 | 0 |
| VT0e-n.txt | 225 | 5,207 | 4,118 | 206 | 34,486 | 114 / 11,129 | 82 / 22,822 | 10 / 535 | 0 (0) | 260 / 0 | 0 | 0 | 0 |
| RF1b-e.txt | 226 | 5,225 | 4,119 | 206 | 34,620 | 114 / 11,081 | 82 / 23,001 | 10 / 538 | 752 (616) | 260 / 0 | 591 | 63 | 3,589 |
| RF1b-er.txt | 226 | 5,225 | 4,119 | 206 | 34,620 | 114 / 11,081 | 82 / 23,001 | 10 / 538 | 752 (616) | 260 / 0 | 591 | 70 | 0 |
| GC2a-n.txt | 225 | 5,219 | 4,119 | 206 | 36,663 | 114 / 11,575 | 82 / 24,537 | 10 / 551 | 0 (0) | 780 / 771 | 2,242 | 46 | 276 |
| FG2a-n.txt | 202 | 4,060 | 3,962 | 202 | 33,233 | 113 / 10,546 | 81 / 22,336 | 8 / 351 | 0 (0) | 737 / 734 | 4 | 335 | 0 |
| CD2a-n.txt | 131 | 2,196 | 2,175 | 131 | 16,237 | 86 / 7,115 | 45 / 9,122 | 0 / 0 | 266 (237) | 243 / 236 | 0 | 179 | 0 |

### Against ZL3b (P loci in common)

| File | Common P loci | Same locus type | Same token count | Para starts both / ref / file | Para ends both / ref / file | Gap lines both / ref / file | Word identity (same-count lines) |
|---|---:|---:|---:|---|---|---|---|
| IT2a-n.txt | 4,118 of 4,119 | 1.000 | 0.717 | 729 / 740 / 774 | 724 / 736 / 772 | 600 / 616 / 636 | 0.924 (23,872 tokens) |
| VT0e-n.txt | 4,118 of 4,119 | 1.000 | 0.717 | 260 / 740 / 260 | 0 / 736 / 0 | 0 / 616 / 0 | 0.923 (23,883 tokens) |
| RF1b-e.txt | 4,119 of 4,119 | 1.000 | 0.732 | 260 / 740 / 260 | 0 / 736 / 0 | 616 / 616 / 616 | 0.849 (24,507 tokens) |
| RF1b-er.txt | 4,119 of 4,119 | 1.000 | 0.732 | 260 / 740 / 260 | 0 / 736 / 0 | 616 / 616 / 616 | 0.933 (24,507 tokens) |
| GC2a-n.txt | 4,119 of 4,119 | 1.000 | 0.600 | 737 / 740 / 780 | 726 / 736 / 771 | 0 / 616 / 0 | needs EVA table (t442b) |
| FG2a-n.txt | 3,962 of 4,119 | 1.000 | 0.608 | 694 / 707 / 737 | 687 / 699 / 734 | 0 / 603 / 0 | needs EVA table (t442b) |
| CD2a-n.txt | 2,175 of 4,119 | 1.000 | 0.649 | 240 / 305 / 243 | 233 / 305 / 236 | 235 / 504 / 237 | needs EVA table (t442b) |

### Against IT2a (P loci in common)

| File | Common P loci | Same locus type | Same token count | Para starts both / ref / file | Para ends both / ref / file | Gap lines both / ref / file | Word identity (same-count lines) |
|---|---:|---:|---:|---|---|---|---|
| ZL3b-n.txt | 4,118 of 4,118 | 1.000 | 0.717 | 729 / 774 / 740 | 724 / 772 / 736 | 600 / 636 / 616 | 0.924 (23,872 tokens) |
| VT0e-n.txt | 4,118 of 4,118 | 1.000 | 0.999 | 260 / 774 / 260 | 0 / 772 / 0 | 0 / 636 / 0 | 0.998 (34,423 tokens) |
| RF1b-e.txt | 4,118 of 4,118 | 1.000 | 0.712 | 260 / 774 / 260 | 0 / 772 / 0 | 600 / 636 / 616 | 0.828 (23,463 tokens) |
| RF1b-er.txt | 4,118 of 4,118 | 1.000 | 0.712 | 260 / 774 / 260 | 0 / 772 / 0 | 600 / 636 / 616 | 0.916 (23,463 tokens) |
| GC2a-n.txt | 4,118 of 4,118 | 1.000 | 0.568 | 732 / 774 / 780 | 722 / 772 / 771 | 0 / 636 / 0 | needs EVA table (t442b) |
| FG2a-n.txt | 3,961 of 4,118 | 1.000 | 0.721 | 737 / 739 / 737 | 732 / 732 / 734 | 0 / 623 / 0 | needs EVA table (t442b) |
| CD2a-n.txt | 2,175 of 4,118 | 1.000 | 0.685 | 241 / 324 / 243 | 234 / 322 / 236 | 235 / 492 / 237 | needs EVA table (t442b) |

Page headers whose $L differs from ZL's: IT2a 0, VT0e 0, RF1b 0, RF1b 0, GC2a 0, FG2a 0, CD2a 0.

