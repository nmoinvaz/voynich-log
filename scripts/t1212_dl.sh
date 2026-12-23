#!/bin/bash
# Build results/t1212/dl: links to every entry of the shared dl folder, plus the gibberish samples
# this machine lacks, taken from the Gaskell repo at the commit and hash in results/t458/sources.md.
cd "$(dirname "$0")/.." || exit 1
dl=$PWD/results/t1212/dl
[ -e "$dl" ] && { echo "$dl exists"; exit 1; }
mkdir -p "$dl/gaskell/gib" "$dl/zip" || exit 1
for e in "$HOME"/Source/voynich-log/dl/*; do ln -s "$e" "$dl/"; done
zip=$dl/zip/gibberish_transcriptions.zip
curl -sSfL -o "$zip" https://github.com/danielgaskell/voynich/raw/d076a7d081f35098fa405928239595afd2e75927/data/gibberish_transcriptions.zip || exit 1
echo "a4bfa58af956603ab6607227ad640e01cb695c7b492c6914488bd30f6d0aebbe  $zip" | shasum -a 256 -c - || exit 1
unzip -q -j "$zip" '*.txt' -d "$dl/gaskell/gib" || exit 1
ls "$dl/gaskell/gib" | wc -l
