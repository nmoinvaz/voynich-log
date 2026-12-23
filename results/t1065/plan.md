# T1065 · Independent recount of T840's label word-division audit

[Issue 668](https://github.com/nmoinvaz/voynich-log/issues/668). Reviewer: surface-laptop-4 runner, who did not write T840.
Inputs: the T840 README and plan, the rule on #443, and the ZL3b-n and IT2a-n files in `dl/ivtff`. Python 3.10 standard library, one process at below-normal priority.
Not opened before my counts are committed: `results/t1035`, `scripts/t1035_*`, `scripts/t840_*`, `scripts/t409*`, `results/t840/*.csv`.
No manuscript decoding.

## Targets (exact integers, no tolerance)

| Quantity | Target |
|---|---:|
| ZL3b eligible label words | 1,072 |
| IT2a eligible label words | 945 |
| Union of T409-admitted label keys | 1,028 |
| Keys: missing / duplicate / empty or unreadable / different letters / identical letters | 146 / 0 / 38 / 199 / 645 |
| Net by class | +156 / 0 / −8 / −5 / −16 |
| ZL words by class | 156 / 0 / 14 / 252 / 650 |
| IT words by class | 0 / 0 / 22 / 257 / 666 |
| D (net on identical-letter keys) | −16 |
| ZL minus IT total | +127 |
| D split on identical keys | raw −11, length filter −5 |
| Comma-key repeat | 621 identical keys, D −22, all-class net +105 |

## Rule

supported if the 1,072, 945, 645, D = −16 and the four-way split (+156, −8, −5, −16) reproduce exactly under the conventions below. refuted if one fails under that reading, with a concrete case (file:line). undecided if a check cannot run.
Also compared, descriptive only: key counts per class, words per side per class, gains per side, the raw/filter split, the comma repeat, the all-locator sensitivity (net +128 expected).

## Recount procedure (from the T840 text)

1. Take every L locus in file order. Remove comments, take the first alternative, read a drawing break as a dot, strip braces and other tags, split on dots or commas. Nonempty pieces are raw.
2. Keep pieces made only of lowercase a–z, then those with two or more glyphs. That count is the eligible words.
3. Key = page plus numeric locus. Classify once, in order: duplicate, missing, empty or unreadable (concatenation of all raw pieces), different readable concatenations, identical nonempty readable concatenations.
4. Per class: keys, eligible words per side, net, gross gains per side. Only the identical class counts toward D.
5. Two loci are outside T409's locator pattern (ZL fRos.110 `/L0`, IT2a f89v2.26 `!Lf`), per the #443 clarification. They are excluded from the main partition and counted as missing when the other side admits the key. An all-locator sensitivity admits both.

## Conventions the text leaves unstated

I freeze these as the primary reading before the first run. Each gets a toggle, and its measured effect goes in the README's unstated-steps table. After the counts are committed I read T409/T840 code and adopt its convention where it differs, labeled as adopted afterward.

| # | Step | Primary reading | Alternatives toggled |
|---|---|---|---|
| 1 | L locus pattern | `<page.NNN,Mt>` with marker in `@ + * = & ~` and a type `L` plus one letter or digit | any marker |
| 2 | Page and number | page = text before the last dot; number = digits after it | none |
| 3 | Comment | remove `<!...>` | none |
| 4 | First alternative | `[a:b]` becomes `a` | second alternative |
| 5 | Drawing break | `<->` becomes a dot | removed |
| 6 | Braces | remove `{` and `}`, keep contents | remove brace and contents |
| 7 | Other tags and `@NNN;` | remove other `<...>`; `@NNN;` stays in the piece and makes it unreadable | remove `@NNN;` |
| 8 | Glyph for the 2+ filter | units cth, ckh, cph, cfh, ch, sh, other letter | ch and sh only; every letter |
| 9 | Padding after the locus `>` | strip whitespace | none |
| 10 | Empty-key class | a key with a locus line but no raw pieces is "empty" | none |

## Checks

1. Locus count per file and exclusions.
2. Each target above, exact.
3. A self-copy of each file gives zero in every class.
4. Swapping ZL and IT flips every signed number.
5. Each toggle rerun and diffed, to fill the unstated-steps table.
6. Two runs byte-identical.
