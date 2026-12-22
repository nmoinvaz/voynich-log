# from ~/w550; at most 4 processes at nice -n 10 (python without -I: numpy lives in the user site)
nice -n 10 python3 -B -u scripts/t947_recount.py results/t947 dl/ivtff controls
J='{"code_reading":{"filt":"az","units":"chsh","apos":"keep","pages":"num"}}'
for c in IT2a-B ZL3b-B IT2a-A ZL3b-A; do nice -n 10 python3 -B -u scripts/t947_recount.py results/t947 dl/ivtff "primary_$c" "$J" before 4000 $c & done; wait
# sensitivity: same call with the variants in sensitivity.csv's first column, 1000 shuffles
nice -n 10 python3 -B scripts/t947_edges.py results/t947 dl/ivtff
