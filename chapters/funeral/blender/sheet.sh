#!/bin/zsh
# ./sheet.sh room a b c   look-dev frames on one sheet: work/<room>/sheet.png
cd "$(dirname $0)"; room=$1; shift; /Applications/Blender.app/Contents/MacOS/Blender -b -P $room.py -- look $@ 2>&1 | grep -E '^\[|rror|Trace|line|islands' | head -40
.venv/bin/python - $room $@ <<'P'
import sys; from PIL import Image
n=sys.argv[2:]; c=2 if len(n)<5 else 3; w,h=(960,540) if c==2 else (800,450); S=Image.new('RGB',(c*w,-(-len(n)//c)*h))
for i,k in enumerate(n): S.paste(Image.open(f'work/{sys.argv[1]}/{k}.png').convert('RGB').resize((w,h)),((i%c)*w,(i//c)*h))
S.save(f'work/{sys.argv[1]}/sheet.png')
P
