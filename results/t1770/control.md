## T1770 positive control: marks planted inside Latin words

Unplanted Latin: 534,301 words; fixed reader returns the same list: yes.

| Plant | Marks planted | Old reader words / original | Fixed reader + norm equals original | End lock original | End lock old | End lock fixed | Pass |
|---|---:|---:|---|---:|---:|---:|---|
| Camsa-like (0.19 per word) | 101,585 | 1.190 | yes | 0.3367 | 0.3344 | 0.3367 | pass |
| Barasana-like (0.59 per word) | 315,079 | 1.590 | yes | 0.3367 | 0.3474 | 0.3367 | pass |

| Wrapper mode | Reader in the script | Reader in a worker process | Start method | Pass |
|---|---|---|---|---|
| old | bible_u | bible_u | fork | pass |
| fixed | fixed_bible_u | fixed_bible_u | fork | pass |

Positive control: pass.
