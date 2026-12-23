# T1017 · Which IVTFF readers join across a boundary?

**Refuted.** The filed limit was ten scripts. Even without the artificial paragraph end or any
explicit sensitivity option, more than ten implementations join words across real drawing breaks.
The finding is about parsing. No manuscript score, gate or earlier verdict was rerun.

[Issue #620](https://github.com/nmoinvaz/voynich-log/issues/620) · [Plan](plan.md) · [Fixture](fixture.txt)
· [Census](census.csv) · [Reader totals](summary.csv)

| Distinct scripts | Readers | Any fixture join | Drawing or comma | Drawing | Comma | Nonzero net in a cell |
|---|---:|---:|---:|---:|---:|---:|
| Filing snapshot, including shared readers | 101 | 100 | 69 | 60 | 21 | 62 |
| Later additions | 4 | 4 | 1 | 0 | 1 | 1 |
| Full range, including shared readers | 105 | 104 | 70 | 60 | 22 | 63 |
| Full range, explicit options set aside | 104 | 103 | 50 | 50 | 1 | 43 |
| Scripts numbered T800–T1007 alone | 86 | 85 | 52 | 42 | 21 | 50 |

The filing snapshot at `27b5db70` contains 462 files. [Inventory](inventory.csv) adds the 12 files
from T957–960 and T1007 present by `0c2b0cd8`. T1007 uses the already counted T442 reader.
The first row decides. The other rows show how much the definition matters. Drawing covers
`<->` and `<~>`. Count a script once if any of its paths qualifies. A nonzero cell means splitting
the joined marks together increases or decreases the token count in at least one of the four inputs.

## Real marks and token counts

| Mark | ZL3b A | ZL3b B | IT2a A | IT2a B | Joining scripts | Nonzero for this mark |
|---|---:|---:|---:|---:|---:|---:|
| `<->` | 525 | 219 | 559 | 218 | 30 | 28 |
| `<~>` | 0 | 6 | 0 | 0 | 60 | 53 |
| comma | 816 | 1,695 | 0 | 0 | 22 | 21 |
| `<$>` | 234 | 479 | 253 | 491 | 104 | 0 |

[Mark counts](marks.csv) cover all locus types on A/B pages, excluding comments and locators.
All 1,512 paragraph ends in the complete files are terminal, including those outside A/B.
The fixture puts one inside a word sequence to expose the effect of tag deletion. T894 inserts
a space. T955 leaves the literal marker in a single field under its default convention. This
counts as one unsplit field. Neither behavior changes a real token count at that mark.
The six tilde breaks are on f34r.4–9 in ZL3b B. They explain the entire change for many readers.

### T974 check against T1003

| Cell | Accepted | Net at `<->` | Net at `<~>` | Combined | Combined / accepted | Different local positions |
|---|---:|---:|---:|---:|---:|---:|
| ZL3b A | 10,672 | 522 | 0 | 522 | 4.89% | 1,636 |
| ZL3b B | 22,782 | 214 | 6 | 220 | 0.97% | 1,005 |
| IT2a A | 10,534 | 547 | 0 | 547 | 5.19% | 1,834 |
| IT2a B | 22,584 | 213 | 0 | 213 | 0.94% | 975 |

T974 and the reviewed convention in T1003 reproduce the [published inventory](../t1003/README.md)
independently. T834, T843, T848 and T859 return the same totals. The wider T827, T828, T830 and
T831 input includes nonparagraph loci. Its numbers differ even though the boundary rule agrees.

## Findings linked to joining readers

[Exposure by finding](exposure.csv) gives the scripts for every entry. [Consumers](consumers.csv)
lists delegations separately. The table below lists each finding once, giving precedence to the
first applicable row. IDs come from the owning and consuming tasks at the supplemental cutoff.

| Reader exposure | Count | Findings |
|---|---:|---|
| A non-option path moves tokens in an A/B comparison | 48 | F894 F895 F896 F897 F898 F899 F900 F902 F903 F904 F909 F910 F911 F913 F915 F916 F917 F919 F927 F929 F931 F936 F938 F945 F946 F949 F951 F955 F958 F963 F972 F974 F980 F1003 F1013 F1014 F1027 F1028 F1032 F1035 F1059 F1066 F1072 F1075 F1084 F1086 F1092 F1095 |
| Additional links through explicit options | 22 | F952 F975 F977 F984 F985 F990 F992 F993 F994 F995 F996 F1009 F1010 F1033 F1034 F1046 F1047 F1048 F1058 F1073 F1082 F1098 |
| Other drawing or comma paths with zero net change | 2 | F947 F954 |
| Internal paragraph end alone | 80 | F901 F907 F908 F912 F914 F921 F923 F925 F926 F928 F930 F933 F934 F942 F943 F944 F948 F953 F956 F957 F959 F960 F961 F964 F965 F966 F969 F971 F973 F976 F978 F981 F982 F983 F988 F989 F991 F997 F998 F999 F1000 F1002 F1004 F1006 F1007 F1008 F1011 F1015 F1016 F1017 F1019 F1021 F1023 F1024 F1025 F1029 F1030 F1031 F1036 F1037 F1038 F1039 F1040 F1042 F1043 F1044 F1045 F1049 F1050 F1051 F1052 F1053 F1054 F1056 F1065 F1088 F1091 F1099 F1101 F1102 |

The links include inventories, reproductions, gates and controls. They are deliberately broader
than the set of findings whose deciding samples change. For example, T808 checks readability
with a different parse from its paragraph lengths. T760 takes only the first word. T930
uses GC2a in the study, so the A/B files exercise its splitting rule only. T866's fixture
invokes the Lz readers T435 and T451. T451 joins commas by default, but no Lz token reaches
these A/B cells. The other comma joins are alternate settings or sensitivity checks.
A script can expose an option without the published result ever selecting it.

## How to read the files

- [Census](census.csv) gives net increases per mark. [Combined](combined.csv) splits all joins
  together and includes the accepted baseline where a real internal mark can join. Codes are in
  order `<->`, `<~>`, comma, `<$>`. Letters `s`, `j` and `d` mean space, join and drop.
- [Positions](positions.csv) gives percentages of baseline tokens and changed positions where
  comparable token sequences are available. Compare the same ordinal within a locus, including
  added or lost positions. One cut can shift a whole suffix. Never carry that shift to the next
  line. A blank means no comparable list or no denominator. Net change can be smaller than the
  mark count because of adjacent punctuation, unreadable words and filters.
- The comparison ends at tokenization. P uses numbered folios and paragraph text, all includes
  other numbered loci, full allows named pages, and L, Lz, LP, Cc and PRCL restrict locus kinds.
  Phrase excludes quire T. Register uses the T810 page pattern. Interior omits first lines and
  both edge slots. GC is the T788/T930 splitting rule applied to the two audit files.
  The remaining specialized frames identify a native stream, paragraph filter or single page.
  For embedded readers the cited cleanup and word filter are reproduced on that input frame.
  Counts for those readers describe tokenization before later site, page and eligibility checks.
- Direct checks run isolated local parser definitions on the committed fixture and on each
  mark separately, against both dot and abutting controls. The toy supplies a matching locator,
  bypasses T790's minimum page size and retains the input to T872's selection. The T790 counts
  restore the 40-word floor. Import-time jobs and embedded loops have cited source readings.
  No downloaded Python is executed. Pure metadata, continuous character counts, rewrites that
  emit no words, and decoding work are outside this word-parser census.

| Path checks | Count |
|---|---:|
| Fixture | 121 |
| Cited source | 24 |
| Total | 145 |

## Replay

Run from the worktree root with the two pinned commits available locally. Set `DATA` to the
download directory containing `ivtff/`. The first command regenerates the tables. The second
checks every generated byte. The last must exit nonzero with T974's class mismatch.

```sh
nice -n 10 python3 -I -B scripts/t1017_census.py "$DATA"
nice -n 10 python3 -I -B scripts/t1017_census.py "$DATA" --verify
nice -n 10 python3 -I -B scripts/t1017_census.py "$DATA" --mutate
```

| Input | SHA-256 |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
