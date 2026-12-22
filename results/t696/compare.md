# T696: T618 cells rerun on dh170

Verdict: reproduced. Control passed: True. Binary sha256 142bca59e870e61cebc029aa9b366a25a95f87b9bb9251ba89478cfc084c3c7e against T618's d8fc1fab54e88bfd7429f541286727ac1ae4538044e3634479df275f75956154: different.

| Cell | Field | T618 | T696 | Equal | Equal as printed in t618.md |
|---|---|---:|---:|---|---|
| t580 L seed 1 | acc | 0.116405500479693 | 0.116405500479693 | yes | yes |
| t580 L seed 1 | score | -3.0993500829 | -3.0993500829 | yes | yes |
| t535 La seed 1 | acc | 0.07624764101488782 | 0.07624764101488782 | yes | yes |
| t535 La seed 1 | score | -3.0960108173 | -3.0960108173 | yes | yes |

## Other fields

| Cell | Field | T618 | T696 | Equal |
|---|---|---:|---:|---|
| t580 L seed 1 | split_match | 0.6920434782608695 | 0.6920434782608695 | yes |
| t580 L seed 1 | split_start | 0.6951304347826087 | 0.6951304347826087 | yes |
| t580 L seed 1 | moved | 0.016565217391304347 | 0.016565217391304347 | yes |
| t580 L seed 1 | choice_tokens | 0.7465652173913043 | 0.7465652173913043 | yes |
| t580 L seed 1 | choice_types | 840 | 840 | yes |
| t580 L seed 1 | sure_tokens | 1.0 | 1.0 | yes |
| t580 L seed 1 | units_start | 29073 | 29073 | yes |
| t580 L seed 1 | units_end | 29073 | 29073 | yes |
| t580 L seed 1 | units_true | 34397 | 34397 | yes |
| t580 L seed 1 | keyed | 770 | 770 | yes |
| t580 L seed 1 | score_recomputed | -3.0993500828639005 | -3.0993500828639005 | yes |
| t580 L seed 1 | moves | 1000000 | 1000000 | yes |
| t580 L seed 1 | restarts | 128 | 128 | yes |
| t580 L seed 1 | order | 5 | 5 | yes |
| t580 L seed 1 | rate | 0.1 | 0.1 | yes |
| t580 L seed 1 | seconds | 168 | 2248 | |
| t535 La seed 1 | split_match | 0.711949904331188 | 0.711949904331188 | yes |
| t535 La seed 1 | split_start | 0.712036875978431 | 0.712036875978431 | yes |
| t535 La seed 1 | moved | 0.00017394329448599757 | 0.00017394329448599757 | yes |
| t535 La seed 1 | choice_tokens | 0.5290920160027831 | 0.5290920160027831 | yes |
| t535 La seed 1 | choice_types | 270 | 270 | yes |
| t535 La seed 1 | sure_tokens | 0.8661071490694033 | 0.8661071490694033 | yes |
| t535 La seed 1 | units_start | 32192 | 32192 | yes |
| t535 La seed 1 | units_end | 32192 | 32192 | yes |
| t535 La seed 1 | units_true | 38152 | 38152 | yes |
| t535 La seed 1 | keyed | 495 | 495 | yes |
| t535 La seed 1 | score_recomputed | -3.0960108172965732 | -3.0960108172965732 | yes |
| t535 La seed 1 | moves | 1000000 | 1000000 | yes |
| t535 La seed 1 | restarts | 128 | 128 | yes |
| t535 La seed 1 | order | 5 | 5 | yes |
| t535 La seed 1 | rate | 0.1 | 0.1 | yes |
| t535 La seed 1 | seconds | 203 | 2797 | |
