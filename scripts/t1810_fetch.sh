#!/bin/bash
# T1810: fetch the T1808 training texts listed in results/t1808/SOURCES.md into DL/t1808_corpus and check each sha256.
# Usage: t1810_fetch.sh DL
set -eu
out=$1/t1808_corpus
check() {
    local got
    got=$(shasum -a 256 "$out/$1" | cut -d' ' -f1)
    echo "$1 $got $([ "$got" = "$2" ] && echo ok || echo DIFFERS)"
    [ "$got" = "$2" ]
}
get() {
    local file=$out/$1
    if [ ! -f "$file" ]; then
        mkdir -p "$(dirname "$file")"
        curl -fsSL --retry 3 -o "$file.part" "$2"
        mv "$file.part" "$file"
    fi
    check "$1" "$3"
}
# raw.githubusercontent.com answered 503, so the Perseus file comes through the GitHub API.
celsus=celsus/phi0836.phi002.perseus-lat6.xml
if [ ! -f "$out/$celsus" ]; then
    mkdir -p "$out/celsus"
    gh api -H 'Accept: application/vnd.github.raw' 'repos/PerseusDL/canonical-latinLit/contents/data/phi0836/phi002/phi0836.phi002.perseus-lat6.xml?ref=2a82ab856b090e632d60112e7b38752af0998a09' >"$out/$celsus.part"
    mv "$out/$celsus.part" "$out/$celsus"
fi
check $celsus 5a0d5e3f85f635abe2292d7d5c5defb429ee82ff58c7280acf3f8802e750a89a
library=https://www.thelatinlibrary.com
get cato/cato.agri.html $library/cato/cato.agri.html 89242461fe7402870a864aa56e5f5a5a98c6b4d10570a1c2dea791a5d4d23f64
get columella/columella.rr10.shtml $library/columella/columella.rr10.shtml bf0484c26289772b94fabd3522c8582a064801e5a040846d6840603f65d673d8
get columella/columella.rr11.shtml $library/columella/columella.rr11.shtml 6df5bdd11e459bb9efa5a8822ba642bbc63bbf31f11156bb5dc1086263e2bc7c
get columella/columella.rr12.shtml $library/columella/columella.rr12.shtml d378e32a2bc049a47ae5a967fb4348e5189b8a283a4ecc5171f0d34350e21eb6
get walahfrid/hortulus.wiki 'https://la.wikisource.org/w/index.php?title=Hortulus&action=raw&oldid=239749' 194dad3dcbfa185a6b6d4e6875f8149c102d048a7538f59672088c939db56c66
