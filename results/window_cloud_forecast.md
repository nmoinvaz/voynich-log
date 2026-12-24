# Can types, one-off share and neighbor link tell a language from a generator? (exploratory)

Command: `python3.14 -B -s scripts/window_cloud_forecast.py`, exit 0, 10 min 54 s at nice 10 with 2 processes. No Voynich value was computed, and no language's values were printed.

Each language is described by its first 10 windows of 11,000 tokens, at 13 spellings: as written, and the 12 uneven settings of T1796 (main share .5, .7, .9 by 2, 3, 4, 6 spellings). A point is inside a language's spread when every statistic lies within z* standard deviations of that spread's mean. z* is set on Latin: 95% of its 38 held-out windows at p .7, n 4 fall inside the spread of its first 10.

| check | result |
|---|---|
| z* | 3.51 |
| Latin as-written held-out windows inside their own spread | 92% |
| languages with 10 windows | 72 of 77 (936 spreads) |
| each language's 11th window, as written, inside its own spread | 70 of 70 |
| no-message generator windows (T795 texts) inside at least one spread | **40 of 40** |
| spreads containing a generator window | median 217, max 303 of 936 |
| languages hit by some generator window | 54 of 72 |
| Latin p .7, n 4 held-out windows inside other spreads | median 188 of 936, across 35 of 72 languages |

Once each language's spread over its own passages is counted, the three statistics place a no-message generator inside a quarter of the language spreads, and a planted Latin passage inside half the languages. They cannot identify a language or separate a language from a generator. Any match on them, at one window against narrow bands (T1787, T1796 and earlier) or across windows, carries no evidence for a language. Not filed.
