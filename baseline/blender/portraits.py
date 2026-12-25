"""The Last Baselines, all 3,118 of them, painted from 240 sitters.   python3 portraits.py part parts   then   python3 portraits.py pack
Each sitter is a puppet head from people.py with everything about it drawn by lot, rendered small, then gone over with a brush."""
import sys, os, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import people as P
N, OUT = 240, f'{WORK}/portraits'; os.makedirs(OUT, exist_ok=True)
SKIN = ['#f0c8a8', '#e3b393', '#d9a07a', '#c98f68', '#b0764e', '#94603c', '#7a4a2e', '#5f3a26', '#e8bfa0', '#a56a45']; HAIR = ['#f3f1ec', '#d9d6cf', '#9a958c', '#5a5450', '#2a2320', '#1a1614', '#4a3020', '#7a4a28', '#b0662c', '#d8b070', '#8a8a90']
COAT = ['#2f3f5c', '#5c2a2a', '#3f5a42', '#8a6a3a', '#4a4550', '#c8b898', '#7a3a5a', '#2a5a60', '#a8542c', '#6a6a72', '#d8c8a0', '#243028']; BACK = ['#3a4038', '#4a3a2e', '#2e3a44', '#5a4a34', '#42302e', '#33413c', '#6a5a44']
def sitter(i, big=False, **kw):
    r = Room('portraits', ['key'], 100 + i); q = random.Random(9000 + i); old = q.random() ** .6; sk = q.choice(SKIN); hair = q.choice(HAIR[:4] if old > .6 else HAIR[2:]); beardy = q.random()
    o = dict(skin=sk, hair=hair, style=q.choice(['bun', 'crop', 'mop', 'curls', 'bob', 'long', 'ring', 'topknot', 'bald', 'crop', 'bob']), glasses=q.choice([None] * 5 + ['brass', '#2a2422', '#5a3a2a']), beard='full' if beardy < .16 else 'tache' if beardy < .26 else None, nose=q.uniform(.75, 1.3), jaw=q.uniform(.88, 1.16), ear=q.uniform(.85, 1.3), brow=q.uniform(.6, 1.3), hat=q.choice([None] * 9 + ['flat', 'wool']), smile=q.uniform(-.4, 1.0), lid=q.uniform(.001, .008), long=q.uniform(.95, 1.08), cheek=q.uniform(.85, 1.12), step=.0048 if big else .0062); coat = q.choice(COAT); back = q.choice(BACK); shirt = q.choice(['#efe9dc', '#d8d0c0', '#a8b0b8', '#c8a878', '#4a4440'])
    coat, back, shirt = kw.pop('coat', coat), kw.pop('back', back), kw.pop('shirt', shirt); o.update(kw)
    if o['style'] in ('ring', 'bald', 'crop') and o['hat'] is None: pass
    elif o['hat']: o['style'] = q.choice(['crop', 'ring', 'bob'])
    with r.at(Rot(q.uniform(-.5, .5)), Rot(q.uniform(-.06, .06), 'X')): P.head(r, **o)
    S = P.smin
    def tor(p): d = P.many(.05, P.ell(p, (0, .005, -.17), (.155, .11, .16)), P.cap(p, (-.115, .01, -.098), (0, .01, -.055), .055), P.cap(p, (0, .01, -.055), (.115, .01, -.098), .055)); return P.cut(d, P.cap(p, (0, -.14, -.13), (0, -.05, .01), .03, .055), .008)
    P.carve(r, tor, (-.24, -.2, -.36), (.24, .2, .03), .009, q.choice(['cloth', 'knit', 'cloth']), coat, .8); P.carve(r, lambda p: P.many(.02, P.ell(p, (0, .004, -.15), (.125, .098, .14)), P.cap(p, (0, .01, -.07), (0, .012, -.0), .055, .049)), (-.15, -.13, -.3), (.15, .13, .06), .008, 'cloth', shirt)
    r.box((0, .5, 0), (3, .05, 3), 'plaster', back, 0); s = q.choice((-1, 1)); r.light('AREA', 'key', (-.8 * s, -.9, .8), 26, kelvin(q.uniform(3600, 5600)), .5, aim=(0, 0, .1)); r.light('AREA', 'key', (1.1 * s, -.5, .2), 4, kelvin(7000), .6, aim=(0, 0, .1))
    r.build(True); W, H = (640, 800) if big else (160, 200); r.shoot(f'{i:03d}' if not isinstance(big, str) else big, (0, -1.9, .10), (0, 0, .085), 17.5 * .8 if 0 else 14.5, size=(W, H), spp=24 if big else 20)
def paint(im, seed, n=4):
    """a few passes of short strokes, each the colour underneath, big ones first"""
    from scipy import ndimage as nd
    a = np.asarray(im.convert('RGB'), np.float32); h, w, _ = a.shape; g = nd.gaussian_filter(a.mean(-1), 2); ang = np.arctan2(nd.sobel(g, 0), nd.sobel(g, 1)) + pi / 2; q = np.random.default_rng(seed); from PIL import ImageDraw; k = w / 160
    out = im.convert('RGB').copy(); d = ImageDraw.Draw(out)
    for size, cnt in ((3.2, 1100), (1.9, 1700)) if w < 300 else ((2.0, 5000), (1.0, 14000), (.7, 16000)):
        src = np.stack([nd.gaussian_filter(a[..., c], size * k * .45) for c in range(3)], -1); m = int(cnt)
        for y, x, j in zip(q.integers(0, h, m), q.integers(0, w, m), q.normal(0, 7, m)):
            if size < 2.5 and abs(y - h * .47) < h * .16 and abs(x - w * .5) < w * .17: continue      # leave the face alone
            t = ang[y, x] + q.normal(0, .25); L = size * k * q.uniform(1.0, 2.2); c = tuple(int(max(0, min(255, v + j))) for v in src[y, x]); d.line([x - L * cos(t), y - L * sin(t), x + L * cos(t), y + L * sin(t)], fill=c, width=max(1, int(size * k * .62)))
    b = np.asarray(out, np.float32); face = np.exp(-(((np.arange(w) - w / 2) / (w * .24)) ** 2)[None] - (((np.arange(h) - h * .45) / (h * .22)) ** 2)[:, None])[..., None]; b = b * (1 - .8 * face) + a * .8 * face; b *= 1 - .22 * (((np.arange(w) - w / 2) / (w / 2)) ** 2)[None, :, None]; return b.clip(0, 255).astype(np.uint8)
TOM = dict(big='tom', skin='#e6b898', hair='#d9d6cf', style='ring', beard='tache', glasses=None, nose=1.25, jaw=1.05, ear=1.3, brow=1.35, hat=None, smile=-.3, lid=.0035, long=1.05, cheek=1.0, coat='#31456e', back='#4a3a2e', shirt='#efe9dc')
ADA = dict(big='ada', skin='#94603c', hair='#9a958c', style='topknot', beard=None, glasses=None, nose=1.0, jaw=1.0, ear=1.0, brow=1.0, hat=None, smile=.7, lid=.004, long=1.0, cheek=1.05, coat='#5c2a2a', back='#33413c', shirt='#d8d0c0')
if __name__ == '__main__':
    from PIL import Image
    if sys.argv[1] == 'pack':
        A_ = f'{HERE}/../assets/portraits'; os.makedirs(A_, exist_ok=True); S = Image.new('RGB', (16 * 128, 15 * 160))
        for i in range(N): S.paste(Image.fromarray(paint(Image.open(f'{OUT}/{i:03d}.png'), i)).resize((128, 160), Image.LANCZOS), (i % 16 * 128, i // 16 * 160))
        S.save(f'{A_}/all.webp', quality=88); [Image.fromarray(paint(Image.open(f'{OUT}/{k}.png'), 5)).save(f'{A_}/{k}.webp', quality=90) for k in ('tom', 'ada')]
    elif sys.argv[1] == 'big': sitter(900, **TOM); sitter(901, **ADA)
    else:
        for i in range(int(sys.argv[1]), N, int(sys.argv[2])):
            if not os.path.exists(f'{OUT}/{i:03d}.png'): sitter(i)
