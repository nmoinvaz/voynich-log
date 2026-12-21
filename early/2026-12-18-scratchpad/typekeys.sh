#!/bin/bash
# typekeys.sh TERMINAL TEXT: type TEXT one key per argument, spaces as "space"
t=$1; s=$2; keys=()
for ((i = 0; i < ${#s}; i++)); do c=${s:i:1}; [[ $c == " " ]] && keys+=(space) || keys+=("$c"); done
hc keys "$t" "${keys[@]}" >/dev/null
