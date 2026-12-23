# T1169 · T575 paragraph-start replay (#772)

**Supported.** [The published table](replay/t575.md) and final log match byte
for byte. Every integer, seed, p value, control and verdict agrees exactly.
Even the three unrounded inputs to the decision are identical in this run.

The change in glyph mix at B paragraph breaks falls inside the range seen
when each Latin paragraph begins a different chapter. This supports F653's
“explained by control” classification. It does not show that the manuscript's
paragraphs actually change topics.

The [plan](plan.md) records provenance, timing and scope. I inventoried F653's
paragraph inputs in T794. This replay uses T575's code and data. I did not
consult the separate recount.

## Comparison tables

[All scalar pairs and log lines](comparisons.csv) include both source line
numbers. The original directory is [T575](../t575/) and the new directory
is [replay](replay/). JSON indices start at zero and file lines at one.

| File | Exact entries | Different entries | Byte match |
|---|---:|---:|---|
| check.log | 5 | 1 empty field | no |
| arms.json | 530 | 11 last-digit differences | no |
| run.log | 2 | 1 last-digit difference | no |
| t575.json | 53 | 11 last-digit differences | no |
| t575.md | 32 | 0 | yes |
| final.log | 32 | 0 | yes |

| Deciding value | t575.json line in both | Recorded | Replay |
|---|---:|---:|---:|
| Chapter P5 | 15 | 0.00426713642850068 | 0.00426713642850068 |
| B across minus within | 42 | 0.01317794095228636 | 0.01317794095228636 |
| Chapter P95 | 17 | 0.017461169109028864 | 0.017461169109028864 |

## F653

| Quantity | Archive | Replay |
|---|---:|---:|
| B pages | 82 | 82 |
| Paragraphs | 478 | 478 |
| Tokens | 22,996 | 22,996 |
| Running seed 0 across / within pairs | 303 / 1209 | 303 / 1209 |
| Running seed 0 effect and p | +.0014, .3255 | +.0014, .3255 |
| Running mean | −.0000 | −.0000 |
| Running p < .05 | 1/20 | 1/20 |
| Running p > .05 (minimum 18) | 19/20 | 19/20 |
| Chapter p < .05 (minimum 10) | 12/20 | 12/20 |
| Chapter mean | +.0116 | +.0116 |
| Chapter P5 / median / P95 | +.0043 / +.0122 / +.0175 | +.0043 / +.0122 / +.0175 |
| B effect and p | +.0132, .0023 | +.0132, .0023 |
| Herbal | +.0025 | +.0025 |
| Biological | +.0161 | +.0161 |
| Stars | +.0064 | +.0064 |
| Text | +.0253 | +.0253 |
| Other | +.0622 | +.0622 |

All three arms have 20 seeds. No p equals .05, so the published clean-count
inequality and the code give the same result. None of the five descriptive
sections clears .01. The topic range is the empirical spread of chapter
draws. The additional historical interpretation in F653 comes from outside
the committed T575 experiment and was not tested here.

## Differences and checks

- The [original check](../t575/check.log#L4) includes an empty `chapters`
  list. The [replay](replay/check.log#L4) omits it. The committed chapter
  sampler returns only the book count as metadata.
- [T575's plan](../t575/plan.md#L73) lists four C pages. Both
  [recorded](../t575/t575.md#L32) and [replayed](replay/t575.md#L32)
  tables count three, consistent with the overall page count.
- The largest absolute raw difference is 8.33e−17 in section C
  ([original](../t575/t575.json#L83), [replay](replay/t575.json#L83)).
  The only summary log difference is the exploratory mean on line 3.
  These changes are consistent with [unordered set summation](../../scripts/t459_hands.py#L27).
  No seed was selected to improve agreement. The exact locations of last-digit
  differences can change on another run.
- The first execution session ended with signal 15 before producing arms.json.
  The run log was empty. The same command restarted from the registered seeds.
- The first checker stopped on [arms.json line 364](../t575/arms.json#L364)
  because jq expanded exponent notation. The line locator now accepts equivalent
  numeric notation from jq. Exact comparisons still use the two original
  strings. No output was regenerated to fix the checker.

## Reproduction

From the worktree root use the [plan commands](plan.md) in order. The pilot
and worker wrapper are in [t1169_serial.py](../../scripts/t1169_serial.py).
Only pool dispatch changes in run mode. The original program handles check
and final directly. After the run phase and before final, require this check.

```sh
nice -n 10 jq -e '.parse_ok and ([.arms.a[]|select(.p>.05)]|length>=18) and ([.arms.b[]|select(.p<.05)]|length>=10) and ([.arms[][]|select(.p==.05)]|length==0)' results/t1169/replay/arms.json
```

After final, regenerate the table for the local outputs and check it.

```sh
nice -n 10 python3 -I -B scripts/t1169_compare.py
nice -n 10 python3 -I -B scripts/t1169_compare.py --verify
nice -n 10 git diff --exit-code ba64a16a -- scripts/t575_topic.py results/t575
nice -n 10 python3 -I -B scripts/t1169_compare.py --mutate
```

| Command | Exit |
|---|---:|
| mkdir, pilot and check | 0 each |
| run, interrupted | 143 |
| run, unchanged restart | 0 |
| jq control check | 0 |
| final and cmp of t575.md | 0 each |
| First checker, notation guard | 1 |
| Corrected comparison and --verify | 0 each |
| git diff of T575 files | 0 |
| --mutate, in-memory seed change on arms.json line 12 | 1 as expected |
