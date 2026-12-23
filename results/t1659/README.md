# T1659: does the build-up reset at each paragraph or run down the whole page?

Issue #1262. Verdict under [the plan](plan.md): **supported**. The habit resets at each paragraph.

In GC2a the A forms build up with the glyphs written since the paragraph began. With that held, the glyphs
written since the page began add no build-up.

## Deciding values (GC2a, all lines, pooled)

| Value | Bar | Observed | Result |
|---|---|---|---|
| Forecast power per copy, `planted_c` | at least .97 | .9988 | passes |
| Forecast power per copy, `planted_g` | at least .97 | .9922 | passes |
| `planted_c` copies with b_c excluding 0 | at least 18 of 20 | 20 | passes |
| `planted_g` copies with b_g excluding 0 | at least 18 of 20 | 20 | passes |
| b_c, 95% interval | above 0 | +.0690 (+.0398 to +.1023) | build-up in the paragraph |
| b_g, 95% interval | includes 0 | -.0109 (-.0478 to +.0276) | none down the page |

![GC2a slopes, pooled, per pair and by part](score.svg)

## Not deciding (GC2a)

Per glyph pair, all pages ([score.md](score.md) has all rows, and IT2a):

| Pair | b_c | b_c interval | b_g | b_g interval |
|---|---:|---|---:|---|
| ch / sh | +.2290 | +.1657 to +.2938 | +.0419 | -.0235 to +.1111 |
| o / qo | +.0598 | +.0036 to +.1160 | +.0388 | -.0323 to +.1103 |
| t / k | -.0849 | -.1486 to -.0142 | -.1184 | -.1890 to -.0525 |

`t / k` goes the other way. Its A form `t` falls within the paragraph and down the page. No pair has b_g
above 0. The pooled b_g near 0 is partly `ch / sh` and `o / qo` above 0 (neither clear of it) against
`t / k` below.

With and without each paragraph's first line, pooled:

| Lines | b_c | b_c interval | b_g | b_g interval |
|---|---:|---|---:|---|
| all | +.0690 | +.0398 to +.1023 | -.0109 | -.0478 to +.0276 |
| without first lines | +.0488 | +.0079 to +.0948 | -.0093 | -.0538 to +.0327 |

Without first lines the pooled reading is the same. Per pair, only `ch / sh` keeps b_c above 0 there
(`o / qo` +.0442, `t / k` +.0064, both intervals include 0).

By Currier language, pooled:

| Pages | b_c | b_c interval | b_g | b_g interval |
|---|---:|---|---:|---|
| A | +.1992 | +.1363 to +.2609 | -.0521 | -.1093 to +.0168 |
| B | +.0451 | +.0100 to +.0818 | -.0068 | -.0476 to +.0354 |

IT2a (exploratory) reads the same way: b_c +.0674 (+.0353 to +.0998), b_g -.0174 (-.0579 to +.0198).

## Control

GC2a copies, shuffled and planted at +.07 ([control.md](control.md)):

| Arm | Mean b_c | Mean b_g | b_c excludes 0 | b_g excludes 0 |
|---|---:|---:|---:|---:|
| `planted_c` | +.0715 | -.0003 | 20 | 1 |
| `planted_g` | -.0030 | +.0692 | 2 | 20 |
| `null` (not deciding) | -.0048 | +.0045 | 4 | 2 |

The `null` arm's b_c interval excluded 0 in 4 of 20 copies, where 1 is expected (binomial chance of 4 or
more: .016). T1647's `null` arm had 0 of 20. The intervals for b_c may be somewhat narrow. The deciding
b_c interval starts at +.040.

## What the plan got wrong

**The forecast for b_g was tighter than the real fit.** The bar was judged on the forecast and is not
changed.

| Slope | SE read from | SE | Power for +.07 |
|---|---|---:|---:|
| b_c | T1647 control (forecast) | .01401 | .9988 |
| b_c | T1659 control | .01454 | .9978 |
| b_c | the manuscript fit | .01595 | .9924 |
| b_g | T1647 control (forecast) | .01598 | .9922 |
| b_g | T1659 control | .01601 | .9921 |
| b_g | the manuscript fit | .01922 | .9537 |

At the manuscript's own SE, b_g's power is .954, under .97. Both readings: the gate as written (forecast from
T1647) passes; the same gate at the manuscript's SE would not. The first is the fixed rule.

## What this does not show

- It does not show why the habit starts again at a paragraph.
- The b_g interval reaches +.028. A smaller habit running down the page is not ruled out.
- The controls show each slope can be detected. The spill into the other slope was not a bar.

## Commands

Python 3.14, standard library, `nice -n 10`, one process.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1659.py check` | 0 |
| `python3.14 -I -B scripts/t1659.py power` | 0 |
| `python3.14 -I -B scripts/t1659.py control <dl>` | 0 |
| `python3.14 -I -B scripts/t1659.py score <dl>` | 0 |
| `bash scripts/t1659_repeat.sh <dl> <scratch>` | 0 |
| `python3.14 -I -B scripts/t1659_graph.py` | 0 |

The repeat remade the forecast and control under `PYTHONHASHSEED` 0 and the score under 0 to 4. Every file
matched byte for byte ([repeat.log](repeat.log)).
