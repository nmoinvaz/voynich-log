Run 1 of T436 (macmini, 898646e). Its control cases skipped the shuffled copy that T423's job draws before the real solve, so their
solve seeds differ from T423/T429 and they are other solves of the same problems. The Naibbe cases match T429's solves; their
acc_found counts only correctly split words. Every failing solve here (4 at order 5, 3 at order 3) has the true key scoring above
the found key. Fixed in scripts/t436_order5_diag.py; the rerun is in results/t436/.
