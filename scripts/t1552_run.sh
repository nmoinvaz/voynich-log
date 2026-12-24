#!/bin/bash
# Usage: t1552_run.sh WORK PYTHON REPO DL TREE NAME SEED SCRIPT [ARGS...]
# WORK holds two copies of this repository, committed/ and signs/; signs/ has
# t1552_ordinary.py in place of t641_ordinary.py. Placeholders in ARGS: @repo @dl @tree.
set -u
work=$1 py=$2 repo=$3 dl=$4 tree=$5 name=$6 seed=$7 script=$8
shift 8
args=()
for a in "$@"; do
    a=${a//@repo/$repo}; a=${a//@dl/$dl}; a=${a//@tree/$work/$tree}
    args+=("$a")
done
mkdir -p "$work/log/$tree"
cd "$work/$tree" || exit 1
start=$(date +%s)
env PYTHONHASHSEED="$seed" nice -n 10 "$py" -B -s "scripts/$script" ${args[@]+"${args[@]}"} \
    >"$work/log/$tree/$name.out" 2>"$work/log/$tree/$name.err"
status=$?
echo "$tree $name exit=$status seconds=$(($(date +%s) - start))" | tee -a "$work/log/times.txt"
