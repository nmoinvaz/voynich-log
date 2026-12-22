# T894 · Independent recount of T874's second-to-last m

Written before any count was made. Sources used for the rule: `results/t874/plan.md`,
`results/t874/README.md` and the IVTFF files in `dl/ivtff`. The T874 scripts were not read, imported
or run before the recount.

## Hypothesis

T874's counts (ZL3b 68 of 3,580, IT2a 72 of 3,763), its four score rows and its two preflight
margins follow from its stated rule with T442's page set, recomputed without its code.

## Rule as reimplemented (`scripts/t894_recount.py`, standard library only)

* Files: `ZL3b-n.txt`, `IT2a-n.txt`. Pages: folio headers `<fNNN[rv]N>` with `$L=A` or `$L=B`,
  numeric folios only (T442's page set; the rosette page `fRos` is excluded by design).
* Lines: loci whose type field has `P` in second position (paragraph text), numeric line number.
* Text cleaning: drop `<!...>` comments, `<%>`, `<$>`. Word boundaries: `.`, `,`, `<->`, `<~>`.
* A line qualifies when it has at least 4 tokens and every token is only a-z. Lines with any other
  token (`?`, `[a:o]`, `{..}`, `@NNN;`) are excluded whole.
* Remove first and last tokens. n = interior count, k = interior tokens ending in `m`.
* Target slot: the last interior token (penultimate word of the line). X = sum over lines of
  [target ends in m].
* Null: independent uniform permutation of the interior words within each line, so line i gives
  an indicator with probability k_i/n_i. E[X] = sum k_i/n_i. The upper tail P(X >= x_obs) is the
  Poisson-binomial tail, computed by exact convolution (floats, summed from the tail; a Fraction
  convolution cross-checks the first row).
* Rows: reading (ZL3b, IT2a) by sample (all; clean = lines without any comma or drawing gap mark).
  Columns recomputed: X, lines, penultimate rate, earlier m (interior m minus X), earlier slots
  (interior words minus lines), earlier rate, expected X, upper p.
* Preflight: SHA256 of the UTF-8 text of the sorted list of ((page, number), 1, n-1, k) tuples. The
  plan does not fix the repr or whether `number` is int, and whether n is the total token count.
  Variants are tried and the matching one is named. Reported as ambiguity, not as a failure, if a
  variant matches.

## Favors, refutes, abstains

* Supported: every check passes: X, lines, earlier m, earlier slots, interior m, rates, expected X
  to 3 significant figures, p to 3 significant figures, in all four rows, and both hashes match.
* Refuted: any such value differs, with a concrete case (page.line, file:line) that explains it.
  A mismatch traced to `fRos` is reported as such.
* Undecided: a check cannot run (file missing, hash repr cannot be fixed by the plan).
* Strongest alternative: the recorded numbers come from a looser or stricter filter than the
  plan states. A recount that matches under the literal rule excludes that for the counted rows.
  Loader set iteration and end removal are read in `scripts/t874_*.py` only after the recount.

## Controls (run first, output kept)

1. Toy lines with known answers (edge removal, `<->` and `<~>` and comma split, `?` exclusion,
   three-token exclusion).
2. Convolution against brute-force permutation enumeration on small lines.
3. A mutation that keeps the last word must change X on a toy fixture.

## Exploratory (labelled)

Any variant run after seeing a mismatch (for example counting the `fRos` page, or dropping
unreadable tokens instead of the line) is exploratory and does not change the verdict.
