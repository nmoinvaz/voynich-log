# T1105 · FG2a file construction

**Supported.** The two in-memory builds were byte-identical. Each
matched the [T811 file fingerprint and counts](../t811/mapcheck.md)
on the first run. All [15 checks](checks.csv) passed. This verifies
the input supplied to the panel. T811's verdict stands. No panel
scores, seven-pair totals, agreement with ZL openers, CD2a results
or solver runs enter this review.

| Metric | Published | Build 1 | Build 2 |
|---|---:|---:|---:|
| Added gap flags | 639 | 639 | 639 |
| Eligible paragraph lines | 3919 | 3919 | 3919 |
| First token skipped | 22 | 22 | 22 |
| No opener | 0 | 0 | 0 |
| Words with an unreadable unit | 254 | 254 | 254 |
| Paragraph words | 33233 | 33233 | 33233 |

Both builds gave SHA-256
`5b6212d037eae0536c0a74685d17e191ad9ee53c9e261965484f786cad0f5f14`.

An unknown unit anywhere in a word counts against word readability.
Only an unknown **initial** unit prevents the word from supplying
the line opener. Every eligible line had a usable opener, including
those that required skipping the first word.

## Independence and checks

Other runners produced T811 and its parent T646. I read T811's
published plan, report and map check. My T866 and T883 inventories
covered dependencies. T1017 listed the T442 IVTFF reader. T734 and
T757 used T646 routines, and T755 used T742's FG conventions and
checked opener agreement. I wrote T658.

After filing I consulted the original conversion and counting
conventions in T811, T646, T442 and T742. The reconstruction shares
their data and conventions. It imports no reviewed code. Both builds
use the same fresh implementation. The independent reference is
T811's previously published digest.

Commit `45613944` froze the [plan](plan.md) and [toys](toy.csv)
before the first real build. Splitting the digraphs failed the unit,
word inventory and exact byte checks. A separate replay verified
all CSVs byte for byte. No transcription was written to disk.

## Unstated steps

Each row records a specification defect in T811's plan. These
details matter when implementing the conversion without its code.

| Step | Convention used |
|---|---|
| Locator scope | Transform numbered r/v pages with an optional panel digit. A locator admits one optional prefix from `@+*=~&/!`, then an uppercase type and optional word character. Preserve the prefix through the initial whitespace. Non-locus lines pass through after digraph reservation. |
| Digraph timing | Reserve DZ, HZ, PZ and FZ throughout the native file before markup processing, in that order, as `@200;` through `@203;`. Reject collisions. Map each rare three-digit code as one unit. |
| Text and bytes | Preserve angle tags, periods and commas. Within the remaining pieces select the first bracket alternative, keep brace contents and ignore whitespace. Emit UTF-8 with LF after every line. |
| Gap eligibility | Read both drawing marks in the reference P loci after removing comments and hand tags. A mark counts only if followed by another token on that locus. Deduplicate by page and integer locus number. Append one bare `<->` to each matching FG paragraph line. The flag does not locate the gap within the line. |
| Counted records | For the inventory use P loci without slash or exclamation prefixes. Count all their words, even on pages without an A/B tag. Count openers only on nonempty lines with an A/B tag. |
| Readability | Split on periods, commas and `<->`. Count a word containing any question mark as unreadable. Accept an opener with a readable first unit, even if a later unit is unknown. Count a skipped first token only if a later opener is found. |

## Replay

[Input hashes](inputs.csv) cover the following files. Run from the
worktree root with Python's standard library.

```text
/Users/nathan/Source/voynich-log/dl/ivtff/
├── FG2a-n.txt
├── ZL3b-n.txt
└── IT2a-n.txt
results/t442/
└── t442b_tables.json
```

```sh
export DATA=/Users/nathan/Source/voynich-log/dl
nice -n 10 python3 -I -B scripts/t1105_rebuild.py --toy
nice -n 10 python3 -I -B scripts/t1105_rebuild.py --verify
```

Omit `--verify` to regenerate the input and check tables.
This synthetic negative check must exit 1 before loading real inputs.

```sh
nice -n 10 python3 -I -B scripts/t1105_rebuild.py --mutate
```
