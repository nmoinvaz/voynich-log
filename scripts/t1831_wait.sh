#!/bin/bash
# T1831: exits 0 once every keeper has finished, 2 when one gives up, 3 when a sprite finishes no run for an hour, 4 after 24 h.
cd "$(dirname "$0")/.." || exit 1
logs=$HOME/Source/voynich-log/dl/t1828_runs/keeper
end=$((SECONDS + 24 * 3600))
for i in 1 2 3 4; do last[i]=-1; since[i]=$SECONDS; done
while ((SECONDS < end)); do
    finished=0
    for i in 1 2 3 4; do
        log=$logs/voynich-sprite$i-win.log
        if grep -Eq 'gave up|time cap reached' "$log"; then
            echo "sprite$i keeper: $(tail -n 1 "$log")"
            exit 2
        fi
        if grep -Eq ' finished$' "$log"; then
            finished=$((finished + 1))
            continue
        fi
        now=$(sh scripts/t1828_launch.sh "voynich-sprite$i" --status 2> /dev/null | awk '{s += $4} END {print NR ? s : -1}')
        echo "$(date '+%F %T') sprite$i done $now"
        if ((now > last[i])); then
            last[i]=$now
            since[i]=$SECONDS
        elif ((SECONDS - since[i] > 3600)); then
            echo "sprite$i: no run finished for over an hour, done ${last[i]}"
            exit 3
        fi
    done
    if ((finished == 4)); then
        echo "every keeper finished"
        exit 0
    fi
    wait-arriba log "$logs/voynich-sprite4-win.log" --pattern 'finished|gave up|time cap' --timeout 20m > /dev/null
done
echo "24 h passed"
exit 4
