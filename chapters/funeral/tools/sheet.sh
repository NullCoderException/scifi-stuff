#!/bin/bash
# tools/sheet.sh room '{"pos":..}' '{...}' ...   shoots each view in Chrome and tiles them: blender/work/web/<room>.jpg
cd "$(dirname "$0")/.."; r=$1; shift; o=blender/work/web; mkdir -p $o; rm -f $o/_$r-*.png; a=(); i=0; for v in "$@"; do a+=("$o/_$r-$i.png" "$v"); i=$((i+1)); done
node tools/shoot.mjs $r "${a[@]}"; blender/.venv/bin/python - $o $r $i <<'P'
import sys; from PIL import Image
o,r,n=sys.argv[1],sys.argv[2],int(sys.argv[3]); c=2 if n<5 else 3; w=960 if c==2 else 800; h=w*9//16; S=Image.new('RGB',(w*c,h*-(-n//c)))
for i in range(n): S.paste(Image.open(f'{o}/_{r}-{i}.png').convert('RGB').resize((w,h),3),(i%c*w,i//c*h))
S.save(f'{o}/{r}.jpg',quality=88)
P
