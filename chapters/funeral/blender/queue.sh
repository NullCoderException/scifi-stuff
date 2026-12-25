#!/bin/zsh
# ./queue.sh room[:res[:spp]] ...   bake and pack rooms one after another
cd "$(dirname $0)"; for a in $@; do p=(${(s.:.)a}); r=$p[1]; mkdir -p work/$r; /Applications/Blender.app/Contents/MacOS/Blender -b -P $r.py -- bake ${p[2]:-4096} ${p[3]:-256} > work/${r}_bake.log 2>&1; grep -q "\[$r\] done" work/${r}_bake.log && .venv/bin/python pack.py $r >> work/${r}_bake.log 2>&1; tail -1 work/${r}_bake.log; grep -E 'islands|rror' work/${r}_bake.log; done
