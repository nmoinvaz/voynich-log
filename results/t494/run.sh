#!/bin/bash
# usage: run.sh WORKERS PHASE [KIND [LAYOUT]]
cd ~/v/vr && exec nice -n 10 uv run -q --no-project --with numpy python -I -B -u ~/w110/scripts/t494_split_tolerance.py . $HOME/w110/dl/bible $HOME/w110/scripts $HOME/w110/dl $HOME/w110/results/t494 "$@"
