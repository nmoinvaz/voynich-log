# T1445: footnotes in the other Dioscorides loaders

**Verdict: refuted.** Every logged call stands without the editor's footnotes. Twelve tasks print
Dioscorides values through the six loaders; none changes its call, and every value reproduces with
the footnotes kept. Several logged figures and two explanations do not survive.

Method, task list and tests are in `plan.md`, pushed before any footnote-free run.

## Calls

| Task | Finding, logged call | Dioscorides figure, logged to without footnotes | Without | Changed |
|---|---|---|---|---|
| T048 | F057 refuted | repeat 0.34 to 0.00, one-off 1.65 to 0.45 | refuted | no |
| T055 | F058 refuted | excess +0.9% to -0.3% | refuted | no |
| T078 | F078 control-failed | first/later ratio 0.73 to 1.41, under the bar of 2 | control-failed | no |
| T389 | F454, F455 supported | all nine items move; no positive flag or verdict moves | supported | no |
| T677 | F767 supported | eligible pairs 117 to 115, excess pairs 0 to 0 | supported | no |
| T821 | F979 supported | all nine items move on ZL and on IT2a; same verdicts on both | supported (F454 holds) | no |
| T834 | F927 undecided | rho -.646 to -.163, still past -.15 | undecided | no |
| T843 | F931 supported | rho -.651 to -.163, still past -.15 | supported | no |
| T1000 | F1148 supported | replayed rows move with their originals | supported | no |
| T1095 | F1220 supported | replayed lines move with their originals | supported | no |
| T1266 | F1382 supported | recount still agrees with T677 without footnotes | supported | no |
| T1373 | F1459 supported | blind share 53.5% to 15.3%; no deciding row uses it | supported | no |

`audit.csv` has every value and `checks.csv` compares each logged figure with the rerun that keeps
the footnotes. A cell reading `logged` stands for a stored row or table equal to the logged one
within 1e-9; `differs` means it moved. `kept.json` and `without.json` hold the rerun values.

**t1373_blind.py:** its two Dioscorides values are logged at `results/t1373/blind.csv:10-11`. No
finding, rule or deciding row uses them.

## Calls that hold but whose wording does not

- F057 gives Dioscorides a repeat ratio of 0.34 and a one-off ratio of 1.65, inside the band.
  Without footnotes they are 0.00 and 0.45, both outside.
- F058 says Dioscorides is the highest genre, at +0.9%. Without footnotes it is -0.3%, and the
  highest is Liber iuratus at +0.8%.
- F078 says Dioscorides chapters have fewer chapter-unique words in the first line than later
  (ratio 0.73), because plant names recur. Without footnotes the first line has more (ratio 1.41).
- F927 and F931 use Dioscorides to show that longer paragraphs hold shorter words in prose
  (rho -.65). Most of that was the footnotes: the body text gives -.16, .013 past the bar.
  `results/t834/README.md:34` reads the same figure as the effect at chapter scale.

## Unstated steps

| Step | Choice here | Effect |
|---|---|---|
| What counts as a footnote | T1402's: each outermost `<note>` with its content becomes one space | 1943 paragraphs for 1944 (T834, T843), 791 chapters for 800 (T078) |
| `-I` ignores `PYTHONHASHSEED` | `-s -P` with an environment holding only `PYTHONHASHSEED=0` | hash order is fixed |
| numpy is imported by the T834, T843 and T677 code | a placeholder that fails on any call | the T677 functions used here never call it |
| T834 and T843 draw their permutations with numpy | rho and p recomputed in the standard library with own draws | rho matches to four decimals; no draw of 10,000 reaches rho, so p prints as .0001 either way |
| T078's Voynich row | taken as logged (ratio 1.98) | the committed `vx.lines` now keeps brace letters and gives 1.93; deleting them gives 35.0%, 17.6% and 1.98. Both are under 2 |
| Rows other than Dioscorides in T389 and T821 | taken as logged | verdict tables are rebuilt by `t389_report.py`; the logged ones rebuild exactly |
| T1000 and T1095 replay calls | not rerun as replays | both sides read one text, so footnotes cannot separate them |
| T1266 without footnotes | judged against the footnote-free T677 rerun, draws within 3 standard deviations | agrees |
| T1266 fetched its own Dioscorides file | `dl/dioscorides` used | every kept value matches T1266's |

## Text slips

None new in the audited reports and findings. Two nearby ones are already on record:
`results/t389/SUMMARY.md:74` and `findings.csv:456` give 33.0 for a drop that is 32.9 (T1000), and
`findings.csv:768` gives 397 lines for a range that starts at 391 (T1095, T1266).

## Run

```sh
env -i PYTHONHASHSEED=0 nice -n 10 python3.14 -s -P -B scripts/t1445_audit.py <scratch> results/t1445
```

Python 3.14 standard library, one process at a time, `PYTHONHASHSEED=0`, about 10 minutes.
Research checkout at `816e49d8`. The issue names Python 3.10 and another machine; this ran on the
coordinator Mac. No solver was run.

Two runs of the final scripts give byte-identical `audit.csv`, `checks.csv`, `kept.json` and
`without.json`.
