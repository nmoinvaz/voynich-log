#!/bin/bash
# Compare the committed pass 1 outputs with pass 2 byte for byte. Usage: t1598_compare.sh WORKDIR
cd "$(dirname "$0")/../results/t1598" || exit 1
n=0 d=0
for f in logs/* out/*; do
  b=${f##*/} t=${b%.*}
  case $f in logs/*) o=$1/pass2/$t/logs/$b ;; *) o=$1/pass2/${t%.sweep}/kept/$b ;; esac
  n=$((n + 1))
  cmp -s "$f" "$o" || { d=$((d + 1)); echo "differs: $b"; }
done
echo "compared $n files, $d differ"
[ "$d" = 0 ]
