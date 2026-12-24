#!/bin/sh
# usage: scripts/t1793_pre.sh; the reproduction, then the gate twice
cd "$(dirname "$0")/.." || exit 1
sh scripts/t1793_run.sh repro 0 || exit 1
sh scripts/t1793_twice.sh gate
