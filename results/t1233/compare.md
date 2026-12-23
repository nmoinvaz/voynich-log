# T1233 compared values

| File | Byte-identical | Identical after the data folder path is put back |
|---|---|---|
| items.csv | yes | yes |
| line_diffs.csv | yes | yes |
| audit.json | no | yes |
| run.log | no | yes |

| Value | Quoted at | T801 | Replay | Replay value from | Match |
|---|---|---:|---:|---|---|
| T625 lines read | README.md:23 | 4,117 | 4,117 | replayed audit.json | yes |
| T625 role differences | README.md:23 | 1 | 1 | replayed audit.json | yes |
| T658 lines read | README.md:24 | 4,023 | 4,023 | replayed audit.json | yes |
| T658 role differences | README.md:24 | 0 | 0 | replayed audit.json | yes |
| T705 lines read | README.md:25 | 4,023 | 4,023 | replayed audit.json | yes |
| T705 role differences | README.md:25 | 0 | 0 | replayed audit.json | yes |
| T707 lines read | README.md:26 | 4,023 | 4,023 | replayed audit.json | yes |
| T707 role differences | README.md:26 | 0 | 0 | replayed audit.json | yes |
| T760 lines read | README.md:27 | 4,023 | 4,023 | replayed audit.json | yes |
| T760 role differences | README.md:27 | 0 | 0 | replayed audit.json | yes |
| T767 lines read | README.md:28 | 4,023 | 4,023 | replayed audit.json | yes |
| T767 role differences | README.md:28 | 0 | 0 | replayed audit.json | yes |
| T774 lines read | README.md:29 | 4,023 | 4,023 | replayed audit.json | yes |
| T774 role differences | README.md:29 | 0 | 0 | replayed audit.json | yes |
| T775 lines read | README.md:30 | 4,023 | 4,023 | replayed audit.json | yes |
| T775 role differences | README.md:30 | 0 | 0 | replayed audit.json | yes |
| T625 section S paragraphs | README.md:23 | 298 | 298 | replayed audit.json | yes |
| T625 section S paragraphs, logged value | results/t625/t625.md:6 | 298 | 298 | replayed audit.json | yes |
| T658 q above ch | README.md:24 | 62 | 62 | replayed audit.json | yes |
| T658 q above ch, logged value | results/t658/tables.md:360 | 62 | 62 | replayed audit.json | yes |
| T705 breaks | README.md:25 | 550 | 550 | replayed audit.json | yes |
| T705 breaks, logged value | results/t705/gate_IT2a.json:4 | 550 | 550 | replayed audit.json | yes |
| T707 1→2 edges | README.md:26 | 717 | 717 | replayed audit.json | yes |
| T707 1→2 edges, logged value | results/t707/tables.md:30 | 717 | 717 | replayed audit.json | yes |
| T707 2→3 edges | README.md:26 | 648 | 648 | replayed audit.json | yes |
| T707 2→3 edges, logged value | results/t707/tables.md:31 | 648 | 648 | replayed audit.json | yes |
| T707 Middle edges | README.md:26 | 1,420 | 1,420 | replayed audit.json | yes |
| T707 Middle edges, logged value | results/t707/tables.md:32 | 1,420 | 1,420 | replayed audit.json | yes |
| T707 Last edges | README.md:26 | 492 | 492 | replayed audit.json | yes |
| T707 Last edges, logged value | results/t707/tables.md:33 | 492 | 492 | replayed audit.json | yes |
| T760 A pairs | README.md:27 | 136 | 136 | replayed audit.json | yes |
| T760 A pairs, logged value | results/t760/tables.md:11 | 136 | 136 | replayed audit.json | yes |
| T760 B pairs | README.md:27 | 409 | 409 | replayed audit.json | yes |
| T760 B pairs, logged value | results/t760/tables.md:12 | 409 | 409 | replayed audit.json | yes |
| T767 gallows heads | README.md:28 | 626 | 626 | replayed audit.json | yes |
| T767 gallows heads, logged value | results/t767/gate_IT2a.json:3 | 626 | 626 | replayed audit.json | yes |
| T774 units | README.md:29 | 434, 97, 337 | 434, 97, 337 | replayed audit.json; A and B from results/t774/gate_IT2a.json | yes |
| T774 A + B | results/t774/gate_IT2a.json | 434 | 434 | replayed audit.json | yes |
| T775 lines | README.md:30 | 3,265 | 3,265 | replayed audit.json | yes |
| T775 lines, logged value | results/t775/gate_IT2a.json:9 | 3,265 | 3,265 | replayed audit.json | yes |
| T775 paragraphs | README.md:30 | 744 | 744 | replayed audit.json | yes |
| T775 paragraphs, logged value | results/t775/gate_IT2a.json:4 | 744 | 744 | replayed audit.json | yes |
| P lines and unread | README.md:44 | 95, 4,118, 4,023 | 95, 4,118, 4,023 | IT2a-n.txt count, replayed audit.json | yes |
| non-A/B lines T625 reads | README.md:44 | 94 | 94 | replayed audit.json | yes |
| S family read, differ | README.md:40 | 4,023, 0 | 4,023, 0 | replayed audit.json | yes |
| E family read, differ | README.md:41 | 4,023, 0 | 4,023, 0 | replayed audit.json | yes |
| T625 read, differ | README.md:42 | 4,117, 1 | 4,117, 1 | replayed audit.json | yes |
| T625 differences in section S | README.md ("outside T625's section S filter") | 0 | 0 | replayed audit.json | yes |
| control S: lines, differ | README.md:52 | 4,022, 133 | 4,022, 133 | replayed audit.json | yes |
| control T625: lines, differ | README.md:53 | 4,116, 133 | 4,116, 133 | replayed audit.json | yes |
| control E: lines, differ | README.md:54 | 4,023, 139 | 4,023, 139 | replayed audit.json | yes |
| own marks on the same readers | README.md:56 | 0, 0, 1 | 0, 0, 1 | replayed audit.json | yes |
| T794 IT2a role changes, start-only | README.md:60 | 133 | 133 | results/t794/summary.csv | yes |
| T794 IT2a role changes, explicit | README.md:60 | 139 | 139 | results/t794/summary.csv | yes |
| unit overlap S | README.md:68 | 712, 746, 648 | 712, 746, 648 | replayed audit.json | yes |
| unit overlap T625 | README.md:69 | 740, 774, 675 | 740, 774, 675 | replayed audit.json | yes |
| unit overlap E | README.md:70 | 710, 744, 644 | 710, 744, 644 | replayed audit.json | yes |
| T658 pairs tested on IT2a | README.md:74 | 89 | 89 | results/t658/README.md:3 | yes |
| T705 planted effect size | README.md:75 | 1.37 | 1.37 | results/t705/gate_IT2a.json | yes |
| findings T794 flags | README.md ("nine findings") | 9 | 9 | findings.csv F891 | yes |
| F903 eight producers, ids | findings.csv:904 | 8 | 8 | replayed audit.json | yes |
| F903 T625 lines outside S | findings.csv:904 | 1 | 1 | replayed audit.json | yes |
| F903 T625 paragraphs | findings.csv:904 | 298 | 298 | replayed audit.json | yes |
| each arm opens only IT2a-n.txt, verdict own marks | findings.csv:904 | 8 | 8 | replayed audit.json | yes |
