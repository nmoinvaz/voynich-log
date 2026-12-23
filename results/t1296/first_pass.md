# Blind first pass

`scripts/t1296_recount.py`, run once; values in first_pass.json.

Two loader corrections were made before any value was computed, both against the page and word table
in results/t590/plan.md: the drawing mark `<->` splits words (the plan said tags are dropped), and
pages whose name has no folio number (fRos) are left out. With them every leaf and word count of the
table matches except B quire 5 half 2: 471 here, 465 there.
