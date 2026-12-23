# Blind first pass

`scripts/t1296_recount.py`; values in first_pass.json.

The loader departs from plan.md in two places, both checked against the page and word table in
results/t590/plan.md before any measure was computed: the drawing mark `<->` splits words (the plan
said tags are dropped), and pages whose name has no folio number (fRos) are left out. With both,
every leaf and word count of the table matches.
