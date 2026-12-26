#!/bin/bash
# T1821 part B: Timm's jar in a fresh folder. P1: shipped settings rebuild the shipped text; then 2,700 lines.
# Usage: t1821_b_timm.sh WORK
set -eu
src=~/Source/voynich-log/dl/timm_gen/repo/executable
java=/opt/homebrew/opt/openjdk/bin/java
work=$1/timm
od=$(cd "$(dirname "$0")/.." && pwd)/results/t1821/decoy
mkdir -p "$work/stock" "$work/long/generate" "$work/stock/generate" "$od"
cp "$src/text-generator.jar" "$src/conf.properties" "$work/stock/"
cp "$src/text-generator.jar" "$work/long/"
sed 's/^text.lines_to_create=1200/text.lines_to_create=2700/' "$src/conf.properties" >"$work/long/conf.properties"
for run in stock long; do
    (cd "$work/$run" && nice -n 10 "$java" -jar text-generator.jar >run.log 2>&1)
done
cp "$work/long/generate/generated_text.txt" "$work/long.txt"
if cmp -s <(grep -v '^#' "$work/stock/generate/generated_text.txt") <(grep -v '^#' "$src/generate/generated_text.txt"); then
    same=true
else
    same=false
fi
sum() { shasum -a 256 "$1" | cut -d' ' -f1; }
printf '{"control": "P1 shipped settings rebuild the shipped text", "passed": %s, "jar_sha256": "%s", "long_text_sha256": "%s"}\n' \
    "$same" "$(sum "$src/text-generator.jar")" "$(grep -v '^#' "$work/long.txt" | shasum -a 256 | cut -d' ' -f1)" | tee "$od/timm.json"
[ $same = true ]
