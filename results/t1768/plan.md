# T1768 plan (issue #1374)

Does any language favor the same letter pairs across the space as inside its words, as the Voynich
does (F062)? A new test, not a recount. Measure only. No value below is computed yet.

## Inputs

- Bible texts: `~/Source/voynich-log/dl/bible/*.xml`, commit in `COMMIT.txt`
  (44e5fca1bfb369a5da2ee23ebc6f421c88489c5c). Read only.
- Voynich: `~/Source/voynich-log/dl/ivtff/`
  - ZL3b-n.txt, sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc
  - IT2a-n.txt, sha256 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5
- Solver commit 73d38a1c (built per the standing rule; no script here calls it).

## Texts

T402's selection: `bible_u`, T392's `norm`, at least 40,000 words, `alphabetic`, not in T392's
`SKIP`. One choice beyond the issue: files ending in `-tok` are left out, as T392 did. T402's code
did not leave them out, so this drops Vietnamese-tok, a tokenized copy of Vietnamese.

Coptic-NT and Latin are reported and never counted.

## Words and sentences

The same verse segments as `bible_u`, unescaped, lowercased, joined with a space, then NFD with
combining marks (category M) deleted. A word is a run of letters (category L). This differs from
`bible_u`, which splits a word at a combining mark. It is used for every statistic; `bible_u` only
decides the selection.

A sentence ends at a full stop: `.`, Armenian `։`, Arabic `۔`, Hebrew `׃`, Syriac `܁` `܂`, and `:`
in Armenian-PART only, which writes its full stop that way. Verse ends do not split. A text with no
full stops is one long sentence. The whole text is used, not the first 40,000 words.

## Statistic

- Across pair: a word's last letter and the next word's first letter, same sentence.
- Inside pair: two adjacent letters of one word.
- Expected count of a pair in a table: row total x column total / table total.
- Qualifying pair: expected at least 20 in both tables.
- Across value: log(observed / expected). A qualifying pair never seen across is minus infinity,
  which ranks lowest.
- Inside value: log((observed + 0.5) / expected). The 0.5 goes on the observed count only; the
  expected counts come from the raw table.
- rho: Spearman over the qualifying pairs, tied values given their average rank.

## Voynich (not deciding)

T402's paragraph loader, `t328_gap_junction.lines`, on ZL3b and IT2a, Currier A and B apart. Units
are `vx.glyphs`. A sentence is a paragraph line, so no across pair spans a line break. A word with a
character outside a-z is dropped by the loader, and its two neighbors then count as adjacent.

## Positive control, scored first

English, German, French, Spanish, Dutch. In each sentence the letters are joined and cut again into
the same number of words at random places (`random.sample` of the inner positions, so no word is
empty; `random.Random(1768)` fresh for each text). Both tables are counted from the re-cut words.

Pass: rho at least .40 in at least 4 of the 5. Else control-failed, and no language is scored.

## Power forecast, from counts alone

The number of qualifying pairs per text. A text with fewer than 30 is left out and listed. At least
60 counted languages must remain. Else control-failed.

Each text file is one counted language.

The control rho values, the qualifying-pair counts and the counted list are committed before any
language's own rho.

## Decision

Over the counted languages, n = those with rho at least .40:

| n | Verdict |
|---|---|
| 2 or fewer | supported (no grammar reaches the Voynich's stream) |
| 3 to 7 | mixed |
| 8 or more | refuted |

Abstain: control-failed if either gate above fails. Undecided if two runs differ or an input hash
differs from those above.

## Not deciding

- ZL3b and IT2a, A and B, under the same code.
- All texts ranked, Coptic-NT and Latin included.
- Spearman rho across counted languages between each rho and T1767's start share F. F is computed
  here from issue #1373's words, not read from T1767's branch: on the first 120,000 tokens, among
  types with at least 2 tokens and at least 4 letters, the share whose string without its first 1 or
  2 letters (at least 3 left) is also a type.

## Runs

Python 3.14 standard library, one process at `nice -n 10`. Cells are summed in sorted order. The gate
and score steps run twice, with `PYTHONHASHSEED` 0 and 1, and the outputs must be byte-identical.
