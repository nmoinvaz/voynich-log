# First pass (before any distance and before the reviewed code)

Counts only. `counts_reader_matrix.txt` runs 32 reader readings (brace keep/delete, `<->` separator/join, `<~>` separator/join, `[a:b]` first/second, a-z filter or no-`@`/`?` filter) against the five printed section counts, with sections cut by folio number as F046 says. The difference from the target is printed per section.

Result: one reading gives all five counts exactly: brace contents deleted (logged-era loader), `<->` splits words, `<~>` joins, `[a:b]` keeps a, a-z words only, P loci only. Sections: Herbal A = f1 to f25 in language A, Herbal B = f26 to f57 in language B, Bathing B = f75 to f84, Pharma A = f87 to f102, Stars B = f103 to f116. The Herbal A and B bounds were fitted to the counts (nothing in the report states them); the other three are the usual section bounds.

`counts_folio_ranges.txt` is the earlier look that found it (herbal f1 to f66 gave 8,071 and 3,221, so the herbal bounds had to be narrower).

## Distance, blind

`blind_distance.txt` (`scripts/t1413_blind_distance.py`) tries the three readings D1 to D3 of the plan on the first 2,500 words of each section, with L1/n and rms norms. None reproduces any printed value, the order of the ten pairs, or the .0017 to .0171 range (values .005 to .27). The distance definition is not stated in the sources I was allowed; it is taken from the reviewed code next and judged as fitted.
