#!/bin/bash
# ./bake.sh room:res:spp ...   bake and pack rooms one after another
cd "$(dirname "$0")"; PY=${PY:-python3}
for a in "$@"; do IFS=: read -r r res spp <<< "$a"; mkdir -p work/$r; $PY $r.py -- bake ${res:-2048} ${spp:-32} > work/${r}_bake.log 2>&1 && $PY pack.py $r >> work/${r}_bake.log 2>&1; grep -E "islands|baked|rror|MB" work/${r}_bake.log; done
