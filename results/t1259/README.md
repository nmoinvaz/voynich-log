# T1259: independent recount of T725

**Refuted on the plan's strict reading, on one number in F817's text.** F817 and T725's README give `qokain`,
`qokaiin` and `okaiin` as 0.4 to 1.6 times their rate. They run from 0.514 to 1.559, so 0.5 to 1.6. The plan made
every F817 number decisive.

Every number in the issue's hypothesis matches exactly, and the 12 deciding draw-based values are within tolerance.
The slip is already logged (F1198). F1253 logged a similar case as supported, so the call is the coordinator's.

## Checks

| Set | Checks | Failed | Draw-based | Failed |
|---|---:|---:|---:|---:|
| Deciding | 165 | 1 | 12 | 0 |
| Beside | 219 | 1 | 32 | 1 |

All rows are in [checks.csv](checks.csv). The comparison also bends one count and confirms that exactly one more
check fails.

| Cell, continuing lines | Lines | `aiin` opens | Expected | Ratio | `aiin` excess | B closing excess |
|---|---:|---:|---:|---:|---:|---:|
| ZL3b B | 1414 | 202 | 117.28 | 1.722 | +.265 | +.242 |
| IT2a B | 1439 | 198 | 118.38 | 1.673 | +.246 | +.244 |
| GC2a B | 1362 | 172 | 96.32 | 1.786 | +.246 | +.209 |

## Failing cases

| Where | Published | Recounted | Deciding |
|---|---|---|---|
| findings.csv:818, results/t725/README.md:42 | 0.4 to 1.6 | 0.5 to 1.6 (`okaiin` GC2a .514, `qokaiin` GC2a 1.559) | yes |
| results/t725/gate.md:21, ZL3b B paragraph-final Found | 15 of 20 | 18.95 ± 3.02 | no |

The first range holds if `okain` (GC2a .395) is counted, but neither text names it.

The second value replays exactly with T725's seed, `Random(725)`. It is a low draw. Over 20,000 trials the plant is
found at .928, and only 14 of 1000 blocks of 20 trials reach 15 or fewer ([gate_diag.csv](gate_diag.csv)). So the
"untestable" mark on that cell comes from the seed. It does not enter T725's verdict.

## Unstated steps

T725's README, plan, tables and gate do not state these. Each was taken from the reviewed code. The last three
columns give ZL3b / IT2a / GC2a B under the other choice ([unstated.csv](unstated.csv)).

| Step, as the code does it | Other choice | Lines | `aiin` ratio | `aiin` excess of closing excess |
|---|---|---|---|---|
| (as used) | | 1414 / 1439 / 1362 | 1.72 / 1.67 / 1.79 | .265 of .242 / .246 of .244 / .246 of .209 |
| A later line's first word is dropped if it looks like the rest of a split word | keep it | 1902 / 1943 / 1805 | 1.67 / 1.60 / 1.70 | .243 of .270 / .222 of .242 / .221 of .229 |
| Continuing means a next line follows in the same paragraph | count every line | 2325 / 2374 / 2269 | 1.60 / 1.54 / 1.69 | .228 of .207 / .212 of .228 / .218 of .181 |
| The next line's first word is readable and not a split rest | any next line | 1908 / 1939 / 1816 | 1.67 / 1.64 / 1.76 | .244 of .221 / .236 of .226 / .237 of .194 |
| The line's last word is readable | any last word | 1439 / 1440 / 1444 | 1.70 / 1.67 / 1.75 | .256 of .241 / .246 of .245 / .236 of .205 |
| The opener is the first word and must be readable | first readable word | 1432 / 1440 / 1377 | 1.72 / 1.67 / 1.77 | .264 of .237 / .245 of .243 / .241 of .204 |
| `fRos` pages are left out | keep them | 1415 / 1439 / 1364 | 1.72 / 1.67 / 1.78 | .264 of .241 / .246 of .244 / .244 of .209 |
| An `@` locus starts a paragraph | ignore `@` | 1415 / 1440 / 1363 | 1.72 / 1.67 / 1.79 | .265 of .241 / .246 of .244 / .246 of .209 |
| `,` splits words | join them | 1333 / 1439 / 1316 | 1.63 / 1.67 / 1.55 | .254 of .237 / .246 of .244 / .195 of .185 |
| `[a:b]` reads as `a` | read `b` | 1420 / 1439 / 1362 | 1.66 / 1.67 / 1.79 | .243 of .234 / .246 of .244 / .246 of .209 |

The split-word rule: a first word is dropped if it never occurs inside a line in its section, or if joining it to the
previous line's last word gives a commoner word. It fires on 248, 248 and 200 of the lines above. On those lines the
"opener" is the second written word.

No switch makes a one-glyph unit rise, and `aiin` stays above 1.5 times its rate. "`aiin` alone carries the whole
excess" is weaker. With the first word kept, `aiin` carries 90%, 92% and 96% of it.

Other unstated steps, taken as the code has them and not switched:

- A readable word is all a-z. The split-word rule counts inner words per section.
- GC2a is read through `results/t442/t442b_tables.json`.
- The first glyph is `cth`, `ckh`, `cph`, `cfh`, `ch`, `sh` or one letter.
- "Without paragraph-first lines" drops those lines after the sample is built.
- Word lists break ties by word. The planted unit breaks ties by unit. The plant size rounds half up.

## Independence

The plan was pushed first (a94acb9d). The blind pass (78e6d6e2, [blind/](blind/)) used only the documents listed in
the plan. It did not match: it had 1970 / 1952 / 1935 lines and `aiin` at 1.65 / 1.59 / 1.67, because the line
selection is not in those documents.

The reviewed scripts were read after that commit, and their conventions adopted. None is imported or run. The gate's
order of random draws was copied too, so the `Random(725)` replay shows reproduction, not independence. All 12 gate
rows replay exactly. The verdict on draw-based values uses this task's own seeds.

## Run

Python 3.10.0 standard library, one process, below-normal priority. `D` is the ledger's `dl` folder. All exit 0.

```sh
python -I -B scripts/t1259_recount.py $D results/t1259/run
python -I -B scripts/t1259_compare.py $D . results/t1259/run results/t1259
python -I -B scripts/t1259_unstated.py $D . results/t1259
python -I -B scripts/t1259_gate_diag.py $D results/t1259
```

A second run of all four gave byte-identical files.
