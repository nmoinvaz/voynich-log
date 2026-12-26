#!/bin/sh
# Stages the T1820 window on fleet machines: t1827_stage.sh STEP MACHINE... Plan: results/t1827/plan.md.
#   copy   the 480 problem files, their hashes, both solvers' source and the timing script, to ~/t1827
#   build  gibbs_t1801 and gibbs_t1818
#   hash   checks every problem file
#   all    copy, build, hash
#   time   starts the two timed restarts in a terminal that outlives this shell
#   wait   returns when the timed restarts end, or after 2 hours (read "ended")
#   pull   copies the machine's records to dl/t1827_stage/machines/MACHINE
# SPRITE_RSH is the remote shell rsync uses to reach a sprite.
set -eu
W=$(cd "$(dirname "$0")/.." && pwd)
DL=$HOME/Source/voynich-log/dl
step=$1
shift
push() { rsync -az -e "$rsh" "$@"; }
on() { hc exec --on "$m" --timeout 600 -- bash -c "set -e; export PATH=\"\$HOME/.cargo/bin:/.sprite/bin:\$PATH\"; $1"; }

copy() {
    on 'mkdir -p t1827/problems t1827/src t1827/bin'
    push "$DL/t1820_window/problems/" "$m:t1827/problems/"
    push "$W/results/t1820/problems.sha256" "$W/scripts/t1827_timing.sh" "$m:t1827/"
    push --exclude target "$W/gibbs_t1801" "$W/gibbs_t1818" "$m:t1827/src/"
}

build() {
    on 'cd t1827
        for c in gibbs_t1801 gibbs_t1818; do
            CARGO_TARGET_DIR="$PWD/target" nice -n 10 cargo build -q --release -j2 --locked --manifest-path "src/$c/Cargo.toml"
            cp "target/release/$c" bin/
        done
        rustc --version > rustc.txt
        sha256sum bin/gibbs_t1801 bin/gibbs_t1818 > bins.sha256'
}

check() {
    on 'cd t1827/problems
        if command -v shasum > /dev/null; then tool=shasum; sum="shasum -a 256"; else tool=sha256sum; sum=sha256sum; fi
        code=0
        nice -n 10 $sum -c ../problems.sha256 > ../hash.log 2>&1 || code=$?
        { echo "tool $tool"; echo "exit $code"; echo "ok $(grep -c ": OK$" ../hash.log)"; echo "files $(ls -A | wc -l)"; } > ../hash.txt
        cat ../hash.txt'
}

for m; do
case $m in *sprite*) rsh=$SPRITE_RSH ;; *) rsh=ssh ;; esac
echo "$step $m: start $(date +%T)"
case $step in
copy) copy ;;
build) build ;;
hash) check ;;
all) copy; build; check ;;
time)
    seed=$(python3.14 -B -s "$W/scripts/t1827_checks.py" seed)
    hc run --bg --outlive-parent --no-notify --on "$m" --name t1827-time -- \
        bash t1827/t1827_timing.sh t1827/out t1827/problems/latin-control-B.txt t1827/bin "$seed" "100 3 100 100 50" ;;
wait) hc wait "$m/t1827-time" --timeout 7200 --json ;;
pull)
    on 'cd t1827
        { echo "runs_dirs $(find . -type d -name runs | wc -l)"; echo "reports $(find . -name "*.report" | sort | tr "\n" " ")"; } > after.txt'
    mkdir -p "$DL/t1827_stage/machines/$m"
    push --exclude /problems --exclude /src --exclude /target --exclude /bin --exclude /out/input \
        "$m:t1827/" "$DL/t1827_stage/machines/$m/" ;;
*) echo "unknown step $step" >&2; exit 2 ;;
esac
echo "$step $m: done $(date +%T)"
done
