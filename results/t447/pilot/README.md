# T447 pilot (exploratory, 2026-12-21)

Inputs: the real-text solver input of T436's control case for Latin, Italian, French, Spanish and English at order 5 (captured from `t436_order5_diag.case(("control", lang))`, seeds as in T436), run with moves 4,000,000.

- `restarts.txt`: 32 restarts each, at noise 1e-3 and .1. One line per restart: input, noise, then that restart's best penalized score and per-letter score. Printed by one added line at the end of each restart in `solve()` of 777b4b9: `eprintln!("restart {sb:.6} {:.10}", tb / p.nsc);`.
- `curves.txt`: 8 restarts each (Latin, Italian, Spanish, English), at both noises. One line per restart: its best score at 1%, 2%, 5%, 10%, 25% and 50% of its moves, then at the end. Printed by recording `sb` when the move index reaches each mark in the fast loop.

Findings (F534): the best key appears in 1 to 3 of 32 restarts in each solved run (Latin 1e-3: restart 31 only; French .1: restart 32 only). 62 of 64 restarts are within 1 nat of their final score by half their moves; the 4 restarts that reached the solved key made their jump by then (one by 10%, two by 25%, one by 50%).
