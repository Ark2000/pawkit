#!/bin/sh
# some.sh <folder> <scale> <samples> 6-tall 6-wide ...: render several landscapes, two at a time.
out=$1;scale=$2;samples=$3;shift 3
printf '%s\n' "$@" | xargs -P 2 -I{} sh -c 'n={};bash "$(dirname "'"$0"'")/run.sh" scenes.py "'"$out"'" ${n%-*} ${n#*-} '"$scale $samples"' > "'"$out"'/log-$n.txt" 2>&1; grep -v WARNING "'"$out"'/log-$n.txt" | tail -4 | cut -c1-300'
