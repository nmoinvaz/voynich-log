#!/bin/bash
SP=$(dirname "$0")
for t in la5 it5 fr5 es5; do for z in 0.001 0.1; do
  body=$(awk '{ $4 = 4000000; $5 = 32; print }' $SP/bench/$t.body)
  VOYNICH_INIT_NOISE=$z nice -n 10 $SP/per/target/release/anneal <<< "$body" 2>&1 >/dev/null | sed "s/^/$t $z /"
done; done
