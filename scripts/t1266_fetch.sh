#!/bin/sh
# Fetch the panel source texts into a new directory: t1266_fetch.sh DEST
dest=$1
[ -n "$dest" ] && [ ! -e "$dest" ] || { echo "give a new directory"; exit 1; }
mkdir -p "$dest/pliny" "$dest/apicius" "$dest/dioscorides" "$dest/magic" "$dest/verse" "$dest/regimen" "$dest/gaskell/gib" "$dest/zip" || exit 1
get() { curl -sSfL --retry 2 -o "$dest/$1" "$2" && echo "ok $1 $2" || echo "FAIL $1 $2"; }
get pliny/phi0978.phi001.perseus-lat2.xml https://raw.githubusercontent.com/PerseusDL/canonical-latinLit/master/data/phi0978/phi001/phi0978.phi001.perseus-lat2.xml
for i in 1 2 3 4 5; do get apicius/apicius$i.shtml https://www.thelatinlibrary.com/apicius/apicius$i.shtml; done
get magic/juratus.htm https://www.esotericarchives.com/juratus/juratus.htm
get verse/dante.txt https://www.gutenberg.org/cache/epub/1012/pg1012.txt
get verse/hymni.html https://www.thelatinlibrary.com/hymni.html
get dioscorides/dioscorides.xml https://raw.githubusercontent.com/OpenGreekAndLatin/First1KGreek/master/data/tlg0656/tlg001/tlg0656.tlg001.1st1K-grc1.xml
d='0 1 2 3 4 5 6 7 8 9 A B C D E F G H I J K L M N O P Q R S T U V W X Y Z'
n=0
for a in '' 1 2; do
  for b in $d; do
    p=$a$b
    [ "$p" = 0 ] && continue
    n=$((n + 1)); [ $n -gt 104 ] && break
    get regimen/_P$p.HTM https://www.intratext.com/IXT/LAT0580/_P$p.HTM
    echo "_P$p.HTM" >> "$dest/regimen/pages.txt"
  done
done
get zip/gib.zip https://github.com/danielgaskell/voynich/raw/d076a7d081f35098fa405928239595afd2e75927/data/gibberish_transcriptions.zip
unzip -q -j "$dest/zip/gib.zip" '*.txt' -d "$dest/gaskell/gib" || echo "FAIL unzip"
