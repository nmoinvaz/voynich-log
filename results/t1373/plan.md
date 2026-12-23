# T1373 · Recount of paragraph initials

Base `f04365f227d76f25e72aba53a54cd59a5f154ab1`. Freeze and push before
any count. Sources before review are #976, results/t154.md, tasks.csv:155
and findings.csv:151–152. No earlier code or superseded run until the
blind outputs are committed. Work serially at reduced priority. Measure
transcription and layout only.

## Deciding values

Every count, percentage, baseline (including repeats), one-sided p and
call below decides. Row labels refer to results/t154.md. Each pair of
lines gives first words and matched comparison words in that order.
Rates are percentages. The p values use the published significant digits
(two for nontrivial values, suppress trailing zeros). Printed 0 is a
displayed computational zero, not a claim of zero probability.

| Lines | Group and transform | First n | First rate | Comparison n | Comparison rate | Ordinary rate on each line | p |
|---|---|---:|---:|---:|---:|---:|---:|
| 5–8 | Latin flourish vs first letter dropped | 1500 | 90.0 | 58327 | 7.7 | 90.3 | 0 |
| 14–16 | A drop p/f | 92 | 60.9 | 61 | 80.3 | 80.6 | 1 |
| 17–19 | A p/f to t/k | 92 | 37.0 | 61 | 54.1 | 80.6 | .99 |
| 20–22 | A p/f to k/t | 92 | 30.4 | 61 | 49.2 | 80.6 | .99 |
| 23–25 | A drop t/k | 97 | 62.9 | 610 | 78.7 | 80.6 | 1 |
| 38–40 | B drop p/f | 270 | 68.5 | 158 | 89.2 | 86.7 | 1 |
| 41–43 | B p/f to t/k | 270 | 22.6 | 158 | 57.0 | 86.7 | 1 |
| 44–46 | B p/f to k/t | 270 | 25.2 | 158 | 55.1 | 86.7 | 1 |
| 47–49 | B drop t/k | 137 | 70.8 | 1025 | 69.8 | 86.7 | .44 |

| Lines | Layout | Paragraphs | First word with p/f | Remaining first line | Later lines |
|---|---|---:|---:|---:|---:|
| 10,55 | A | 234 | 42.7 | 14.6 | 0.6 |
| 34,56 | B | 478 | 58.6 | 16.5 | 1.1 |

| Line | Unit | Count | Unchanged | Drop tall | p/f to t/k |
|---|---|---:|---:|---:|---:|
| 31 | Herbal A page | 95 | 1.1 | 14.7 | 3.2 |
| 32 | Dioscorides chapter | 834 | 60.2 | | |

Also compare the F150 restatements at findings.csv:151 (drop, mid-line,
ordinary, Latin, recurrence as above and whole-percent range 23–37 across
the four p/f title swaps), the six F151 rates at findings.csv:152, the
Latin pass, F150 refuted and F151 supported. The F151 call is descriptive.
Check first word > rest of first line > later lines in both layouts.
No new significance test. Check the descriptive recurrence ordering too.

## Blind conventions

* Read ZL3b-n in file order. Retain numeric panels, paragraph loci and
  header language A or B. Record illustration H for the herbal subset.
  Start a paragraph on a new page, @ or <%>. Respect explicit ends.
  Prefer first alternatives, remove comments and markup, keep the contents
  of braces, treat dots, uncertain commas and drawing gaps as breaks.
  Require clean alphabetic tokens. Record the first retained token per
  paragraph, the rest of its first line and all later lines. Use EVA
  compound gallows and ch/sh as units. Match plain initial p/f and t/k
  separately. For the positional shares, check for p or f anywhere in
  each spelling, including embedded forms. Count tokens, not types.
* Within layout, build lookup frequencies from all non-paragraph-first
  words. Ordinary recurrence counts tokens with a second such occurrence.
  For mid-line examples initially take nonedge positions. Remove just the
  initial glyph, or replace only initial p/f by t/k or k/t respectively.
  Include empty results as misses. Test transformed spelling membership
  in the lookup. Compare each title group with the corresponding mid-line
  group by the inclusive upper hypergeometric tail, using raw hit counts.
* For herbal A take the first retained word per page. Test unchanged,
  stripped of an initial p/f/t/k, and p/f to t/k against all following
  words on that page. Leave ineligible initials unchanged provisionally.
* Locate the supplied Latin and Dioscorides texts without reading earlier
  scripts. Provisionally use lowercase alphabetic tokens and contiguous
  blocks of 40 Latin words for 1500 synthetic paragraphs. Prefix a unique
  marker to first words and drop it. Drop the first letter from the
  comparison words. Use the same lookup, ordinary and significance rules.
  For Dioscorides use chapter boundaries, test the title headword against
  body words in its own chapter. Record any ambiguous or unavailable cut.
  The report does not specify editions, normalization, slices, paragraph
  boundaries, eligibility or title selection fully. Do not tune to match.
* Commit blind counts and controls before inspection. Rebuild unstated
  choices from the reviewed source without importing or executing it or
  its dependencies. Record each choice and effect in unstated.csv. Compare
  the committed and historical brace handling side by side, including
  kept vs deleted contents. Use the convention that generated the logged
  report if different. The superseded run is diagnostic only.

## Rule

Exact equality after formatting to each published precision. Integer
counts and categories are exact. Tolerance is zero on rendered values.
Use the reviewed formatting if it differs from provisional formatting.
Each comparison in checks.csv identifies its source line. Report raw
numerators and denominators separately. No sampling allowance.

Check the Latin positive control first. A transform passes for a layout
if its first-word share is within ten percentage points of the ordinary
share and above the comparison share at one-sided Fisher p < .01. Apply
the reviewed bounds and eligibility if the source clarifies them. Check
each layout and transform separately and report whether any passes.
A failed control precludes inference about decoration. Recurrence and
positional shares are independent descriptive checks. The recount is
supported if every deciding value and call matches, refuted on a mismatch
under the logged convention with a concrete case, undecided if a required
check cannot run. Compare two runs byte for byte.
