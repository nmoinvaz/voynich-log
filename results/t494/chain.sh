#!/bin/bash
cd ~/w110/results/t494
for kind in count shift mix; do for ly in A B; do ./run.sh 4 grid $kind $ly > grid_${kind}_${ly}.log 2>&1; done; done
echo finished > chain.done
