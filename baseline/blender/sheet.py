"""python3 sheet.py room a b c   puts look-dev frames side by side in work/sheet.png"""
import sys; from PIL import Image
n = sys.argv[2:]; I = [Image.open(f'work/{sys.argv[1]}/{k}.png').convert('RGB') for k in n]; w, h = 960, 540; c = 1 if len(n) < 3 else 2; S = Image.new('RGB', (c * w, -(-len(n) // c) * h))
for i, m in enumerate(I): m.thumbnail((w, h)); S.paste(m, (i % c * w, i // c * h))
S.save('work/sheet.png')
