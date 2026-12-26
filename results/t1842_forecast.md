# T1842 forecast: the window's controls with the space-aware decipherer

gibbs_t1841 and the problem builder `scripts/t1841_space.py`, both frozen in F1923 (main at d9e18321). Plan:
`results/t1842/plan.md`. Written before any of the window's 80 control runs is solved with gibbs_t1841. Every number here
comes from T1841's development cipher or from T1831's control runs under gibbs_t1818.

## Development runs

T1841's window-style development cipher: 8,414 words of the Latin Bible, enciphered as the window's controls are and
given T1806's noise as `t1841-dev`. T1820's schedule, restart seeds `restart_seed("t1841-<arm>", 3, r)` for r = 0 to 7
(seed 3 is the window's), 2 workers. Accuracy is T1806's letter score of each restart.

| solver, key | arm | restarts 0 to 7 | best joint | best-joint accuracy | sec per restart |
|---|---|---|---:|---:|---:|
| gibbs_t1818, one | clean | .885 .885 .073 .042 .218 .887 .208 .145 | r 1 | .885 | 38 |
| gibbs_t1818, one | noisy | .080 .098 .092 .120 .153 .066 .079 .164 | r 7 | .164 | 120 |
| gibbs_t1841, one | clean | .182 .092 .914 .351 .914 .913 .049 .136 | r 2 | .914 | 107 |
| gibbs_t1841, one | noisy | .261 .116 .843 .127 .839 .079 .061 .073 | r 4 | .839 | 195 |
| gibbs_t1841, two | clean | .196 .092 .914 .351 .914 .913 .049 .159 | r 2 | .914 | 71 |
| gibbs_t1841, two | noisy | .261 .116 .843 .127 .839 .079 .061 .073 | r 4 | .839 | 147 |

## Gate dry run

The gate is rule 3 of the plan: at least 90 of the 120 cells have power. Its arms are the 80 control runs themselves,
at restart seeds `restart_seed(problem, 3, r)` for r = 0 to 23. Running them at those seeds is the task, so they are not
run here. The dry run is the same procedure on the development cipher: both keys, clean and noisy, the window's seed 3
scheme, 8 restarts. All four arms pass .80 at their best joint (.914, .914, .839, .839). With gibbs_t1818 the noisy arm
read .164, as T1831's noisy controls failed (highest .734). In every arm the best-joint restart was one of the restarts
that found the reading, so picking by joint cost nothing.

## Strongest competitor

The gain is a property of the development cipher, not of the solver: Latin, one Bible text, part A's size. Under it the
letter models least like Latin and the larger part B stay below .80 when noisy. T1831's controls show where that would
bite. Under gibbs_t1818, coptic B noisy read .361, hebrew A noisy .094 and hebrew B clean .148, a search failure on a
clean text. The 10 letter models are the arms that tell the two apart: the competitor predicts that the pairs with power
are the European letter models at most (latin, herbal, italian, german, czech, french, spanish), 14 pairs or 84 cells,
under the gate even if all of them pass. The solver account predicts power that does not depend on the letter model.

T1831's controls under gibbs_t1818, for reference:

| model | A | B | A noisy | B noisy |
|---|---:|---:|---:|---:|
| latin | .890 | .901 | .713 | .718 |
| herbal | .870 | .896 | .697 | .701 |
| italian | .875 | .900 | .706 | .731 |
| german | .898 | .910 | .721 | .627 |
| czech | .872 | .898 | .685 | .734 |
| french | .893 | .903 | .698 | .719 |
| spanish | .887 | .898 | .705 | .723 |
| greek | .879 | .892 | .694 | .709 |
| hebrew | .849 | .148 | .094 | .706 |
| coptic | .885 | .899 | .711 | .361 |

Key one; key two differs by at most .010.

## Weakest effect

The weakest effect the rule claims to detect is 15 of the 20 pairs with all four controls at .80, so 90 cells.

* **One control.** On the development cipher the restarts that found the reading agree to .004 (.839 and .843 noisy;
  .913 and .914 clean). A part A control scores about 30,000 letters, so the sampling error of one score is about .002.
  A control whose reading is at .81 or more passes; one at .80 ± .005 is a coin flip.
* **Search.** Two of 8 noisy restarts found the reading. At that rate, the chance that none of 24 does is .75^24 =
  .001. At 1 in 8 it is .875^24 = .04. A pair needs all four of its controls, so at 1 in 8 a pair loses power to search
  alone about 15% of the time.
* **Margin.** The noisy reading sat .075 under the clean one on the development cipher (.839 against .914), and the
  clean reading rose .029 over gibbs_t1818's (.914 against .885). Carried to T1831's clean controls, part A noisy lands
  at .80 to .85 and part B noisy at .85 to .87, before hebrew B's clean failure.

## Forecast

Between 8 and 18 pairs with power, most likely 12 to 15, so 72 to 90 cells. The gate at 90 sits at the top of that
range. Part A noisy controls carry most of the risk: their forecast margin over .80 is .00 to .05. Hebrew decides one
pair on its own: its clean B control failed the search under gibbs_t1818. Both outcomes are reachable: 20 pairs passing
gives 120 cells and 14 or fewer gives at most 84.
