# T1656 · Doubtful spaces and the sh/ch link

**Control-failed at the forecast gate.** The counts-only simulation
recovered the planted contrast in 45.8% of copies, below the required
95%. The rule stops here. The real contrast is unknown. This result
leaves both proposed explanations open.

| Step | Observed | Bar | Action |
|---|---:|---:|---|
| Synthetic +.10, interval excludes zero | 458/1000 | 950/1000 | Stop |
| One-arm positive control | Unrun | 18/20 | Withheld |
| ZL3b comma gap, dot gap and difference | Unmeasured | See plan.md | Withheld |

No following word was linked to an sh/ch token. The two gaps and
their language breakdowns therefore have no estimates. A withheld
value must not be read as zero. IT2a marks no doubtful spaces, so
the exploratory comparison does not apply.

## Boundaries available before scoring

| ZL3b | Lines with an eligible twin | Dot ch | Dot sh | Comma ch | Comma sh | Commas |
|---|---:|---:|---:|---:|---:|---:|
| All | 2514 | 2292 | 1667 | 197 | 64 | 261 |
| Currier A | 861 | 811 | 498 | 89 | 30 | 119 |
| Currier B | 1623 | 1461 | 1144 | 107 | 34 | 141 |
| Other or unassigned | 30 | 20 | 25 | 1 | 0 | 1 |

The doubtful side is much smaller than the certain side. Only 64 sh
tokens precede a comma in the original masked layout. Labels move
within twin during simulation, so those counts can change per copy.
Every copy had enough capacity for the plant and yielded a defined
interval. The low recovery rate reflects intervals containing zero.

| Reading | Eligible lines before twin selection | Interior tokens | Twin types paired | Readable comma boundaries before twin selection |
|---|---:|---:|---:|---:|
| ZL3b | 3845 | 26258 | 17 | 2395 |
| IT2a | 3833 | 25726 | 18 | 0 |

T1652 uses interior counts to select types. This test also includes
eligible first words. It requires a single dot or comma directly
between readable slots. Skipping over an unreadable word would
leave the mark ambiguous. No drawing gaps count. The scripts reduce
words to a readability mask and left-hand twin labels. They never
calculate a following word's q flag from a manuscript pair.

## Exposure and limits

The [coordinator's exposure note on #1259](https://github.com/nmoinvaz/voynich-log/issues/1259#issuecomment-8005002295)
reports a broader count of paragraph spaces and a difference in
q frequency by mark after y-final words. The coordinator saw no
sh/ch gap. I read that note after the forecast was frozen. The
broader count includes boundaries outside our eligible sample.
No value from that exposure entered the simulation.

The forecast uses one marginal q probability from interior type
counts, 4379/26258. It assumes independent synthetic flags before
the plant. The exposure note gives a reason actual rates may vary
by separator. The forecast is conditional on the stated assumptions,
not a measurement of actual recovery on manuscript outcomes.
No bar, baseline or sample definition changed. The plan's scoring
and control stages were conditional and never opened.

Earlier work motivates the comparison. T619 and T1652 found an
association after accounting for line composition or position.
T680 and T741 show that boundary marks can depend on position.
T744 reports reader overlap descriptively after its own failed
control. A comma records reader uncertainty. Inferring physical
width would require measurements of the page.

## Audit and repetition

Base 0e8157d40cd8bce38c88bc5cbfbd08ff7153bbe7. The protocol was
pushed at 5d00c93c. Lists and marginal counts were pushed at
e2c79f1c before counting marked boundaries. The forecast script
was frozen at 479c7312. The plan with the failed forecast was
pushed at 5f21dd8e. See types.csv for input digests, twins.csv for
the lists, counts.csv and by_twin.csv for denominators, synthetic.csv
for planted intervals and forecast.csv for the decision.

RUN denotes the 3.14 interpreter with `-I -B` at niceness 10.
Use one process. Set DATA to the local dl directory with the two
normalized files in ivtff/. Set OUT to results/t1656 and use a
fresh subdirectory for the repeat. T and F below denote
scripts/t1656_twins.py and scripts/t1656_forecast.py.

| Command | First exit | Repeat exit |
|---|---:|---:|
| RUN T --verify | 0 | 0 |
| RUN T --mutate | 1 expected | 1 expected |
| RUN F --verify | 0 | — |
| RUN F --mutate | 1 expected | — |
| RUN T DATA OUT | 0 | 0 |
| RUN F DATA OUT | 0 | 0 |
| Byte comparison of each CSV | — | 0 each |

The forecast fixture compares whole-line resampling with a direct
calculation using the same draws. The implementation stores line
multiplicities separately for each draw. It checks a bound against
overflow. All six generated files matched byte for byte. Labels,
slots and draws use file order, sorted indices or explicit keys.
No value depends on hash iteration, so the conditional hash sweep
does not apply.
