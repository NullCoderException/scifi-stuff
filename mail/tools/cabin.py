"""The two cabins, at every age, path-traced from the chair.

    python mail/tools/cabin.py STATE out_dir [--width 5400] [--samples 160] [--fonts dir]

STATE is dov0..dov4 or ines0..ines2. Writes STATE.exr (light and depth, equirectangular, 210 by 140 degrees).
tools/develop.py turns those into what the browser loads.

The only light is the window. At these speeds everything ahead is squeezed into a spot a few hundredths of
a degree wide, so it is a sun lamp with almost no width, and the shadows are as sharp as they get.
"""
import sys, os, math, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from kit import *
import kit, tree

ap = argparse.ArgumentParser(); ap.add_argument('state'); ap.add_argument('out'); ap.add_argument('--width', type=int, default=5400); ap.add_argument('--samples', type=int, default=160); ap.add_argument('--fonts', default='fonts'); ap.add_argument('--flat', action='store_true')
A = ap.parse_args(); WHO, AGE = A.state[:-1], int(A.state[-1]); DOV = WHO == 'dov'; TMP = os.path.join(A.out, 'tex-' + A.state); os.makedirs(TMP, exist_ok=True)
rnd = np.random.RandomState(11 + AGE + 40 * DOV)
EYE = (0, -2.45, 1.42); X0, X1, Y0, Y1, H = -1.95, 1.95, -3.3, 1.6, 2.56
WIN = np.array([.48, Y1, 2.0]); RAY = np.array([-.25, -.94, -.72]); RAY = RAY / np.linalg.norm(RAY); WR = .34
beam = lambda y=None, z=None: WIN + RAY * ((y - WIN[1]) / RAY[1] if y is not None else (z - WIN[2]) / RAY[2])
HAND = {'dov': ('NothingYouCouldDo.ttf', 1.0), 'ines': ('ArchitectsDaughter.ttf', .92)}
kit.reset(); S = bpy.context.scene

# ---- things with writing on -------------------------------------------------
def font(name, px): return ImageFont.truetype(os.path.join(A.fonts, name), int(px))
def save(im, name): p = os.path.join(TMP, name + '.png'); im.save(p); return p
WORDS = {'dov': 'I got to the top of the lift as your doors shut and stood there waving at what turned out to be the wrong window. Same line, same place at the other end. Supper was some kind of pie. It is a good reason. You will be annoyed. Half the ceilings in the family quarter are coming down and nobody aboard can plaster. There was a mayor at breakfast. ' * 3,
         'ines': 'Whatever my clock says when I write to you, yours will say three times that when you read it. It goes up in threes after that. I have checked it twice. I am supposed to be surveying the harbour when we dock. I will do the survey when it holds still. ' * 4}
def letter(who, seed, lines=15, head=None):
    r = np.random.RandomState(seed); im = Image.new('RGB', (620, 860), (240, 232, 212)); d = ImageDraw.Draw(im); f = font(HAND[who][0], 30 * HAND[who][1]); w = WORDS[who].split(); i = r.randint(60); y = 60; d.text((56, y), head or ('Ines,' if who == 'dov' else 'Dov,'), font=f, fill=(34, 40, 72)); y += 62
    for _ in range(lines):
        s = ''
        while f.getlength(s + ' ' + w[i % len(w)]) < 500: s += ' ' + w[i % len(w)]; i += 1
        d.text((50 + r.uniform(-2, 2), y), s.strip(), font=f, fill=(34, 40, 72)); y += 46
    return image_mat(f'letter-{who}-{seed}', save(im, f'l-{who}-{seed}'), .8, .25)
def chart(seed, w=1100, h=800, big=False):
    """A coast, drawn by somebody careful."""
    y, x = np.mgrid[0:h, 0:w] / 190.; o = seed * 3.1; z = fbm(x + 4 + o * .2, y + 9, 6) + .16 * np.sin(x * .9 + .6) - .35 * (y / (h / 190.) - .52) + .05 * fbm(x * 3 + o, y * 3, 4)
    im = np.ones((h, w, 3)) * np.array([.90, .90, .84]); sea = z < 0; im[sea] = np.array([.74, .83, .86])
    def line(v, c, t=1.): gy, gx = np.gradient(v); d = np.abs(v) / (np.hypot(gx, gy) + 1e-6); k = np.clip(t + .5 - d, 0, 1)[..., None]; im[:] = im * (1 - k) + np.array(c) * k
    for k in range(1, 9): line(z - k * .045, (.62, .50, .36), .5)
    for k in range(1, 7): line(z + k * .05, (.45, .60, .70), .4)
    line(z, (.10, .13, .20), 2.0); I = Image.fromarray((np.clip(im, 0, 1) * 255).astype('uint8')); d = ImageDraw.Draw(I); f = font('ArchitectsDaughter.ttf', 26)
    for i in range(1, 8): d.line([(i * w / 8, 40), (i * w / 8, h - 40)], fill=(150, 160, 165)); 
    for i in range(1, 6): d.line([(40, i * h / 6), (w - 40, i * h / 6)], fill=(150, 160, 165))
    d.rectangle([24, 24, w - 24, h - 24], outline=(30, 36, 50), width=3); r = np.random.RandomState(seed)
    for _ in range(46):
        a, b = r.randint(60, w - 60), r.randint(60, h - 60)
        if sea[b, a]: d.text((a, b), str(r.randint(2, 88)), font=font('ArchitectsDaughter.ttf', 17), fill=(50, 70, 95))
    d.rectangle([w - 340, h - 120, w - 40, h - 40], fill=(232, 231, 218), outline=(30, 36, 50)); d.text((w - 326, h - 114), f'Farrow harbour, no. {seed}', font=f, fill=(30, 36, 50)); d.text((w - 326, h - 80), ['', 'Again', 'Moved', 'Again', 'Sandbar gone', 'Again', 'Again', 'Who moved it', 'Again', 'New island', 'Again', 'No'][seed % 12], font=f, fill=(150, 40, 40))
    return image_mat(f'chart{seed}', save(I, f'chart{seed}'), .85, .2)
def words(txt, name, size=(400, 200), bg=(230, 220, 196), fg=(30, 34, 50), px=60, face='ArchitectsDaughter.ttf'):
    im = Image.new('RGB', size, bg); d = ImageDraw.Draw(im); f = font(face, px); b = d.multiline_textbbox((0, 0), txt, font=f, align='center'); d.multiline_text(((size[0] - b[2]) / 2, (size[1] - b[3] - b[1] * .5) / 2), txt, font=f, fill=fg, align='center'); return image_mat(name, save(im, name), .8)

# ---- materials ----------------------------------------------------------------
oak = wood('oak', 0xa9773f, 0x6d4522, along=1); oakx = wood('oakx', 0xa06c38, 0x64401f, along=0); oakz = wood('oakz', 0x9b6938, 0x5f3c1e, along=2); dark = wood('dark', 0x5a3a22, 0x33200f, along=0); darkz = wood('darkz', 0x5a3a22, 0x33200f, along=2)
pale = wood('pale', 0xd8bd90, 0xb08d5c, along=1); brass = mat('brass', 0xc99a45, .28, 1, scale=22, vary=.18); steel = mat('steel', 0x9aa0a4, .32, 1, scale=30); iron = mat('iron', 0x3b3d40, .5, .8, bump=.4, scale=80)
wall = mat('wall', 0xcdb892 if DOV else 0xc3cfc9, .9, bump=.35, scale=26, vary=.05, dirt=.04 * AGE); panel = mat('panel', 0x5d6f5e if DOV else 0x73899a, .5, bump=.15, scale=30, vary=.06, dirt=.07 * AGE); rib = mat('rib', 0x8d8a7c if DOV else 0xb7c0c2, .42, .0, bump=.2, scale=50, dirt=.2)
plaster = mat('plaster', 0xeae0cc, .92, bump=.2, scale=60, vary=.04); white = mat('china', 0xf1ede4, .16, spec=.6, vary=.03); enamel = mat('enamel', 0x2f5f73, .2, vary=.05); red = mat('red', 0xa2402c, .55, bump=.3, scale=120, sheen=.3); linen = mat('linen', 0xe2d6bd, .95, bump=.5, scale=320, sheen=.4); wool = mat('wool', 0x8e4a35 if DOV else 0x3d5f7c, 1, bump=1, scale=260, sheen=.6, vary=.2); navy = mat('navy', 0x2b3550, 1, bump=.8, scale=240, sheen=.5); tweed = mat('tweed', 0x7a6a4c, 1, bump=1, scale=300, sheen=.5, color2=0x4c4230); leather = mat('leather', 0x7a4a2a, .45, bump=.5, scale=90, dirt=.4); rope = mat('rope', 0xb99b6b, 1, bump=1, scale=180); black = mat('black', 0x16171a, .4)

# ---- the room --------------------------------------------------------------------
def room():
    y = Y0; i = 0
    x = X0
    while x < X1:                                          # floorboards, each its own plank
        w = .155; seg = rnd.uniform(1.2, 2.4); y = Y0 - rnd.uniform(0, 1)
        while y < Y1: 
            L = rnd.uniform(1.5, 2.7); o = box((x + w / 2, y + L / 2, -.012 + rnd.uniform(-.0012, .0012)), (w - .004, L - .004, .024), wood(f'board{i % 5}', [0xa3713c, 0x96652f, 0xb07f47, 0x8d5f30, 0xa77a48][i % 5], [0x6a4522, 0x5c3a1a, 0x7a5228, 0x573618, 0x6d4a26][i % 5], .38, along=1), .0025); y += L; i += 1
        x += w
    box(((X0 + X1) / 2, (Y0 + Y1) / 2, -.06), (4.2, 5.2, .06), black, 0)
    for sx, X in ((-1, X0), (1, X1)):                      # side walls: board-and-batten below, plaster above
        box((X + sx * .05, (Y0 + Y1) / 2, 1.3), (.1, 5.0, 2.7), wall, 0); box((X - sx * .010, (Y0 + Y1) / 2, .48), (.02, 4.9, .96), panel, 0); box((X - sx * .024, (Y0 + Y1) / 2, .975), (.052, 4.9, .035), oak, .008); box((X - sx * .018, (Y0 + Y1) / 2, .055), (.036, 4.9, .11), panel, .006)
        for q in np.arange(Y0 + .2, Y1, .41): box((X - sx * .024, q, .53), (.016, .05, .84), panel, .004)
    box((0, Y0 - .05, 1.3), (4.2, .1, 2.7), wall, 0); box((0, Y0 + .01, .48), (3.9, .02, .96), panel, 0); box((0, Y0 + .024, .975), (3.9, .05, .035), oakx, .008)
    # front bulkhead with the port cut along the way we're going
    b = box((0, Y1 + .17, 1.3), (4.2, .34, 2.75), wall, 0, name='bulkhead'); d = Vector(-RAY); c = cyl(tuple(WIN + RAY * .6), WR, 2.0, black, n=96); c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); m = b.modifiers.new('hole', 'BOOLEAN'); m.object = c; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; c.hide_render = True
    box((0, Y1 - .010, .48), (3.9, .02, .96), panel, 0); box((0, Y1 - .024, .975), (3.9, .05, .035), oakx, .008); box((0, Y1 - .018, .055), (3.9, .036, .11), panel, .006)
    for q in np.arange(X0 + .2, X1, .41): box((q, Y1 - .024, .53), (.05, .016, .84), panel, .004)
    a = np.linspace(0, 2 * np.pi, 96, endpoint=False); u = np.cross(RAY, [0, 0, 1]); u /= np.linalg.norm(u); v = np.cross(RAY, u)
    def rim(r, back=0): P = np.array([WIN + (u * math.cos(q) + v * math.sin(q)) * r for q in a]); t = (Y1 - back - P[:, 1]) / RAY[1]; return P + RAY * t[:, None]
    tube(rim(WR + .035, .012), .030, brass, 14, True); tube(rim(WR + .085, .004), .016, brass, 10, True); R = rim(WR + .062, .020)
    for i in range(0, 96, 8): n = lathe([(0, .012), (.008, .011), (.011, .006), (.012, 0)], R[i], brass, 12, (math.pi / 2, 0, 0))
    tube([WIN + (u * math.cos(q) + v * math.sin(q)) * (WR - .004) - RAY * .27 for q in a], .012, brass, 10, True)
    for q in (-1.02, .98):                                  # the hull's ribs come through
        P = [(X0 + .02, q, 0), (X0 + .02, q, H - .42)] + [(X0 + .40 - .38 * math.cos(t), q, H - .42 + .38 * math.sin(t)) for t in np.linspace(.15, 1.45, 9)] + [(X0 + .42, q, H - .03)]; P += [(-x, y, z) for x, y, z in P[::-1]]
        for dy in (-.035, .035): tube([(x, y + dy, z) for x, y, z in P], .022, rib, 10)
        for k in range(len(P) - 1):
            p, r = np.array(P[k]), np.array(P[k + 1]); L = np.linalg.norm(r - p)
            if L > .05: o = box(tuple((p + r) / 2), (.026, .07, L), rib, 0); o.rotation_euler = Vector(r - p).to_track_quat('Z', 'Y').to_euler() if abs((r - p)[0]) > .01 else (0, 0, 0)
    for sx in (-1, 1): surf(lambda s, t: (sx * (X1 - .40 + .40 * np.cos(t * np.pi / 2)), Y0 + s * (Y1 - Y0), H - .40 + .40 * np.sin(t * np.pi / 2)), 2, 20, plaster if DOV else wall)
    ceiling()
    for x, z, r in ((X1 - .10, 0, .022), (X1 - .10, 0, .022)): tube([(X1 - .075, -2.0, 0), (X1 - .075, -2.0, 2.1), (X1 - .20, -2.0, 2.42), (X1 - .5, -2.0, 2.50), (X1 - .5, 1.5, 2.50)], r, mat('pipe', 0xb87850, .35, .9, scale=20, vary=.2), 14)
    # the slot the post comes out of
    box((X1 - .03, -.42, 1.42), (.06, .36, .26), iron, .012); box((X1 - .064, -.42, 1.45), (.012, .27, .022), black, .002); box((X1 - .066, -.42, 1.53), (.006, .20, .04), brass, .003); box((X1 - .11, -.42, 1.325), (.14, .30, .008), brass, .002); box((X1 - .176, -.42, 1.335), (.006, .30, .028), brass, .002)

def ceiling():
    if not DOV or AGE < 2: box((0, (Y0 + Y1) / 2, H + .02), (4.2, 5.2, .04), plaster if DOV else wall, 0); [box((x, (Y0 + Y1) / 2, H - .008), (.05, 5, .016), rib, .003) for x in (-1.1, 0, 1.1)]; return
    # lemon branches in plaster: stamped leaf by leaf into a height field
    W, Lh = 3.14, 4.9; n = (1500, 2341); img = Image.new('F', n, 0); acc = np.zeros((n[1], n[0]), 'f'); px = n[0] / W; r = np.random.RandomState(5)
    cx, cy = W / 2 + .05, (.55 - Y0)                      # rose over the desk
    def stamp(x, y, ang, L, w, h, lemon=False):
        if AGE == 2 and math.hypot(x - cx, y - cy) > .95 + .25 * math.sin(x * 9): return
        R = int(L * px * .62) + 2; X, Y = int(x * px), int(y * px); x0, x1, y0, y1 = max(0, X - R), min(n[0], X + R), max(0, Y - R), min(n[1], Y + R)
        if x1 <= x0 or y1 <= y0: return
        gy, gx = np.mgrid[y0:y1, x0:x1]; dx, dy = (gx - x * px) / px, (gy - y * px) / px; a, b = dx * math.cos(ang) + dy * math.sin(ang), -dx * math.sin(ang) + dy * math.cos(ang); t = a / L + .5
        if lemon: e = np.sqrt((a / (L * .5)) ** 2 + (b / (w * .5)) ** 2); z = h * np.sqrt(np.clip(1 - e ** 2, 0, 1)) 
        else: hw = w * .5 * np.sin(np.pi * np.clip(t, 0, 1) ** .8) + 1e-6; k = np.abs(b) / hw; z = np.where((t > 0) & (t < 1) & (k < 1), h * (.45 + .55 * k ** .7) * np.clip((1 - k) * 6, 0, 1) * (1 + .10 * np.sin((t * 9 + k * 2.2) * 6.28)), 0)
        s = acc[y0:y1, x0:x1]; np.maximum(s, z, out=s)
    def ring(x, y, R, w, h):
        gy, gx = np.mgrid[0:n[1], 0:n[0]]; d = np.abs(np.hypot(gx / px - x, gy / px - y) - R); np.maximum(acc, h * np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1)), out=acc)
    def spray(x, y, ang, L, turn, k=0):
        N = int(L / .012); p = np.array([x, y]); a = ang
        for i in range(N):
            a += turn / N * (1 + 1.6 * i / N); p = p + .012 * np.array([math.cos(a), math.sin(a)]); stamp(p[0], p[1], a, .03, .022 * (1 - .6 * i / N), .016)
            if i % 7 == 3: s = 1 if (i // 7) % 2 else -1; q = a + s * r.uniform(.6, 1.0); l = r.uniform(.12, .19); stamp(p[0] + math.cos(q) * l * .5, p[1] + math.sin(q) * l * .5, q, l, l * .46, r.uniform(.013, .022))
            if i % 26 == 17: q = a + r.uniform(-1.4, 1.4); stamp(p[0] + math.cos(q) * .07, p[1] + math.sin(q) * .07, q, .125, .085, .034, True)
            if k < 1 and i % 38 == 30: spray(p[0], p[1], a + r.choice([-1, 1]) * .9, L * .55, r.choice([-1, 1]) * 2.4, k + 1)
    for i in range(16): q = i / 16 * 6.2832; stamp(cx + math.cos(q) * .17, cy + math.sin(q) * .17, q, .24, .10, .026)
    for i in range(10): q = i / 10 * 6.2832 + .2; stamp(cx + math.cos(q) * .075, cy + math.sin(q) * .075, q, .13, .062, .034)
    ring(cx, cy, .33, .018, .022); ring(cx, cy, .39, .010, .014); stamp(cx, cy, 0, .10, .10, .045, True)
    for i in range(7): q = i / 7 * 6.2832; spray(cx + math.cos(q) * .42, cy + math.sin(q) * .42, q + .5, 1.25, 1.9)
    if AGE > 2:
        for i in range(26): spray(r.uniform(.1, W - .1), r.uniform(.1, Lh - .1), r.uniform(0, 6.28), r.uniform(.7, 1.2), r.choice([-1, 1]) * r.uniform(1.2, 3))
    np.save(os.path.join(TMP, 'ceil.npy'), acc); q = np.clip(acc / .05, 0, 1) ** .8; im = Image.fromarray((q * 65535).astype('uint16')); p = os.path.join(TMP, 'ceil.png'); im.save(p)
    st = 2; Z = acc[::st, ::st]; h, w = Z.shape; gy, gx = np.mgrid[0:h, 0:w]; V = np.stack([gx * st / px - W / 2, gy * st / px + Y0, H - Z], -1).reshape(-1, 3); i = (gy[:-1, :-1] * w + gx[:-1, :-1]).ravel(); F = np.stack([i, i + w, i + w + 1, i + 1], 1)
    me = bpy.data.meshes.new('ceil'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4)); me.polygons.foreach_set('loop_total', np.full(len(F), 4)); me.update(); me.validate(); link('ceil', me, plaster, True)

# ---- furniture ---------------------------------------------------------------------
def table(c, w, d, h, m=oakx, mz=oakz, drawer=True):
    x, y = c; box((x, y, h - .017), (w, d, .034), m, .006); box((x, y - d / 2 + .06, h - .085), (w - .12, .022, .10), m, .003); box((x, y + d / 2 - .06, h - .085), (w - .12, .022, .10), m, .003)
    for i in (-1, 1):
        box((x + i * (w / 2 - .06), y, h - .085), (.022, d - .12, .10), m, .003)
        for j in (-1, 1): lathe([(0, 0), (.016, 0), (.020, .05), (.026, h * .55), (.030, h - .19), (.022, h - .18), (.030, h - .17), (.030, h - .034)], (x + i * (w / 2 - .06), y + j * (d / 2 - .06), 0), mz, 20)
    if drawer: box((x, y - d / 2 + .046, h - .085), (w * .5, .012, .075), m, .004); lathe([(0, .03), (.010, .028), (.013, .02), (.006, .008), (.006, 0)], (x, y - d / 2 + .04, h - .085), brass, 16, (math.pi / 2, 0, 0))
def chair(c, rot, m=darkz):
    e = bpy.data.objects.new('chair', None); S.collection.objects.link(e); O = []
    O.append(surf(lambda u, v: ((u - .5) * .43, (v - .5) * .41, .455 - .018 * np.sin(u * np.pi) * np.sin(v * np.pi)), 16, 16, dark, True, .026))
    for i in (-1, 1): O += [tube([(i * .19, -.17, .45), (i * .205, -.19, 0)], [.018, .013], m), tube([(i * .17, .17, .45), (i * .19, .21, 0)], [.018, .013], m), tube([(i * .17, .18, .44), (i * .175, .22, .70), (i * .185, .27, .93)], [.016, .015, .012], m), tube([(i * .2, -.18, .2), (i * .185, .195, .2)], .009, m)]
    O.append(tube([(x, .27 + .035 * math.cos(x * 7), .93) for x in np.linspace(-.21, .21, 12)], .020, m)); O += [tube([(x, .19, .45), (x * 1.05, .235, .7), (x * 1.08, .275 + .02 * math.cos(x * 7), .92)], .0075, m, 8) for x in np.linspace(-.12, .12, 5)]
    for o in O: o.parent = e
    e.location = (*c, 0); e.rotation_euler = (0, 0, rot); return e
def bed(x0, x1, y0, y1, messy=1.):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; w, l = x1 - x0, y1 - y0; box((cx, cy, .22), (w, l, .26), oak, .01); box((cx, y0 - .008, .235), (w + .02, .018, .29), oakx, .004); box((x1 - .012, cy, .40), (.024, l, .14), oak, .006); box((cx, cy, .43), (w - .04, l - .04, .18), linen, .05)
    surf(lambda u, v: (x0 + .02 + u * (w + .015), y0 + .02 + v * (l * .72), np.where(u > .97, .53 - (u - .97) * 6, .545 + messy * (.030 * fbm(u * 3.0 + 3, v * 4, 4) + .035 * np.exp(-((u - .55 - .25 * np.sin(v * 5)) / .06) ** 2) * vnoise(u * 3, v * 6)))), 110, 160, wool, True, .012)
    surf(lambda u, v: (x0 + .02 + u * (w + .012), y0 + l * .70 + v * .22, .565 + .02 * fbm(u * 5, v * 3 + 7, 3) + .015 * np.sin(v * np.pi)), 70, 30, linen, True, .01)
    p = lathe([(0, -.09), (.06, -.085), (.14, -.05), (.17, 0), (.14, .05), (.06, .085), (0, .09)], (cx, y1 - .23, .60), linen, 40); p.scale = (w * 2.5, 1.0, .75)
def shelf(x, y0, y1, z, side, d=.22, m=oak): box((x - side * d / 2, (y0 + y1) / 2, z), (d, y1 - y0, .024), m, .003); [box((x - side * d * .45, y, z - .07), (d * .8, .018, .12), oakx, .003) for y in (y0 + .1, y1 - .1)]
COVERS = [0x7a2f28, 0x2c4a5a, 0x4d5a38, 0xb08a45, 0x3b2f4a, 0x86664a, 0xc2b59a, 0x22252c, 0x8a4a2a, 0x3f6a6a]
def books(x, y0, y1, z, side, seed=0, d=.17):
    r = np.random.RandomState(seed); y = y0
    while y < y1 - .05:
        t, h = r.uniform(.016, .046), r.uniform(.17, .25); lean = r.uniform(.0, .02); k = COVERS[r.randint(10)]; m = mat('bk%x' % k, k, .6, bump=.4, scale=160, dirt=.4); dd = d * r.uniform(.75, 1)
        box((x - side * (dd / 2 + .012), y + t / 2, z + h / 2 + .012), (dd, t, h), m, .003, (lean, 0, 0)); box((x - side * (dd / 2 + .008), y + t / 2, z + h / 2 + .014), (dd - .006, t - .006, h + .001 - .008), mat('pages', 0xe6dbbf, .95), 0, (lean, 0, 0))
        if r.rand() < .5: box((x - side * (dd + .0125), y + t / 2, z + h * .75), (.001, t * .8, .012), brass, 0, (lean, 0, 0))
        y += t + .001 + (r.uniform(.05, .14) if r.rand() < .06 else 0)
def mug(c, m=white, rot=0): lathe([(0, 0), (.036, 0), (.040, .004), (.041, .09), (.0385, .092), (.036, .09), (.035, .010), (0, .008)], c, m, 40); a = np.linspace(-1.35, 1.35, 14); tube([(c[0] + math.cos(rot) * (.038 + .028 * math.cos(q)), c[1] + math.sin(rot) * (.038 + .028 * math.cos(q)), c[2] + .048 + .030 * math.sin(q)) for q in a], .0052, m, 10); lathe([(0, .07), (.035, .07)], c, mat('tea', 0x4a2410, .08), 32)
def bottle(c, h=.24, m=None): lathe([(0, 0), (.034, 0), (.038, .01), (.038, h * .58), (.030, h * .68), (.013, h * .78), (.012, h * .96), (.015, h * .97), (.015, h), (.009, h)], c, m or glass('green', 0x6f9f7a), 40)
def jar(c, m=None, h=.13, r=.042): lathe([(0, 0), (r, 0), (r * 1.04, .006), (r * 1.04, h * .8), (r * .86, h * .9), (r * .88, h), (r * .82, h), (r * .80, h * .9), (r * .98, h * .78), (r * .98, .008), (0, .006)], c, m or glass(), 40)
def coat(c, m, side, seed=0, L=1.02, w=.23):
    r = np.random.RandomState(seed); f = r.uniform(0, 6, 4)
    def fn(u, v): a = u * 2 * np.pi; k = w * (.42 + .58 * np.clip(v * 4.2, 0, 1) ** .55) * (1 + .22 * v); fold = 1 + (.10 + .16 * v) * np.sin(a * 5 + f[0] + v * 1.5) + .06 * np.sin(a * 11 + f[1]); return np.cos(a) * k * fold * .42 * 1.0 - side * .10, np.sin(a) * k * fold, -v * L - .02 * np.cos(a * 2) + .012 * np.sin(a * 5 + f[0])
    o = surf(fn, 160, 70, m, True, .006); o.location = c
    for s in (-1, 1): o = surf(lambda u, v: (np.cos(u * 6.283) * .052 * (1 + .12 * np.sin(v * 17 + s)) - side * (.13 + .02 * v), s * (w * .82 + .03 * v) + np.sin(u * 6.283) * .058 * (1 + .1 * np.sin(v * 21)), -.12 - v * .60), 26, 60, m, True, .005); o.location = c
    lathe([(0, 0), (.007, 0), (.007, .06), (.013, .065), (.013, .075), (0, .08)], (c[0] + side * .02, c[1], c[2] - .02), brass, 14, (0, -side * 1.2, 0))
def scarf(c, side, m=red):
    for k, (dy, L) in enumerate(((-.03, .72), (.04, .55))): o = surf(lambda u, v: ((-side) * (.045 + .02 * k + .012 * np.sin(u * 9 + v * 3)), dy + (u - .5) * .15 * (1 - .3 * np.exp(-v * 6)) + .015 * np.sin(v * 6), -v * L), 30, 60, m, True, .008); o.location = c; [tube([(c[0] - side * (.05 + .02 * k), c[1] + dy + (q - .5) * .14, c[2] - L), (c[0] - side * (.05 + .02 * k), c[1] + dy + (q - .5) * .145, c[2] - L - .05)], .002, m, 5) for q in np.linspace(.03, .97, 14)]
def case(c, rot, open_=False, m=leather, s=(.62, .20, .42)):
    e = bpy.data.objects.new('case', None); S.collection.objects.link(e); O = [box((0, 0, s[2] / 2), s, m, .022), box((0, 0, s[2] * .5), (s[0] + .004, s[1] + .004, .006), brass, 0)]
    for x in (-.2, .2): O += [box((x, 0, s[2] / 2), (.035, s[1] + .008, s[2] + .008), mat('strap', 0x4a2c18, .5, bump=.4, scale=80), .004), box((x, -s[1] / 2 - .006, s[2] * .72), (.045, .008, .035), brass, .003)]
    O.append(tube([(-.07, 0, s[2]), (-.06, 0, s[2] + .035), (.06, 0, s[2] + .035), (.07, 0, s[2])], .010, m)); 
    for o in O: o.parent = e
    e.location = c; e.rotation_euler = rot; return e
def wireless(c, face):
    """The set: whatever's happening at Farrow, three years a day."""
    x, y, z = c; box((x, y, z + .13), (.20, .38, .26), dark, .03); fx = x + face * .101; box((fx, y - .06, z + .14), (.006, .20, .18), mat('cloth', 0xb89b62, 1, bump=1, scale=400), .004)
    lathe([(0, .006), (.048, .005), (.052, 0)], (fx, y + .11, z + .175), mat('dial', 0xffc36a, .3, emit=2.2), 40, (0, face * math.pi / 2, 0)); lathe([(.052, 0), (.058, .004), (.056, .012), (.050, .010)], (fx, y + .11, z + .175), brass, 40, (0, face * math.pi / 2, 0)); [lathe([(0, .022), (.016, .020), (.018, 0)], (fx, y + .11 + q, z + .07), black, 24, (0, face * math.pi / 2, 0)) for q in (-.03, .03)]
def pen(c, rot): o = tube([(-.07, 0, 0), (-.05, 0, 0), (.055, 0, 0), (.072, 0, 0)], [.0035, .0048, .0045, .0008], black, 12); o.location = c; o.rotation_euler = (0, 0, rot)
def plate(c, r=.12): lathe([(0, .004), (r * .6, .004), (r * .68, .012), (r, .020), (r, .023), (r * .66, .016), (0, .008)], c, white, 64)
def rug(cx, cy, w, l, a, b):
    m = mat('rug%x' % a, a, 1, bump=1, scale=330, color2=b, sheen=.5, stretch=(1, 6, 1)); o = surf(lambda u, v: (cx + (u - .5) * w, cy + (v - .5) * l, .009 + .006 * fbm(u * 5, v * 7, 3)), 60, 80, m, True, .008); o.rotation_euler = (0, 0, .03)
def pile(c, who, n, seed=0, w=.148, h=.21):
    r = np.random.RandomState(seed); paper = mat('paper', 0xe9dfc6, .85, vary=.03, transl=.15)
    for i in range(n): sheet((c[0] + r.normal(0, .003), c[1] + r.normal(0, .003), c[2] + i * .0016), w, h, letter(who, seed % 7) if i == n - 1 else paper, (0, 0, c[3] + r.normal(0, .03) if len(c) > 3 else r.normal(0, .03)), .0012, i + seed)
def bucket(c, m=steel): lathe([(0, .004), (.105, .004), (.112, .012), (.142, .25), (.148, .255), (.146, .262), (.139, .255), (.108, .014), (0, .012)], c, m, 56); a = np.linspace(0, np.pi, 24); tube([(c[0] + .143 * math.cos(q), c[1] - .10 * math.sin(q) * .9, c[2] + .24 + .075 * math.sin(q)) for q in a], .0035, iron, 8)
def frame(c, w, h, m, rot, fm=dark):
    e = bpy.data.objects.new('frame', None); S.collection.objects.link(e); o = [sheet((0, 0, .004), w, h, m, curl=0), box((0, h / 2, .008), (w + .04, .022, .02), fm, .003), box((0, -h / 2, .008), (w + .04, .022, .02), fm, .003), box((w / 2, 0, .008), (.022, h, .02), fm, .003), box((-w / 2, 0, .008), (.022, h, .02), fm, .003)]
    for q in o: q.parent = e
    e.location = c; e.rotation_euler = rot
RW, LW = (math.pi / 2, 0, -math.pi / 2), (math.pi / 2, 0, math.pi / 2); FW = (math.pi / 2, 0, 0)       # flat things hung on the right, left and front walls
def pinned(c, w, h, m, rot, seed=0): sheet(c, w, h, m, rot, .006, seed); 
def stool(c, h=.46, r=.17): lathe([(0, h - .03), (r * .95, h - .03), (r, h - .02), (r, h - .005), (r * .97, h), (0, h - .004)], (*c, 0), oakx, 48); [tube([(c[0] + math.cos(a) * r * .6, c[1] + math.sin(a) * r * .6, h - .03), (c[0] + math.cos(a) * r * 1.05, c[1] + math.sin(a) * r * 1.05, 0)], [.015, .011], oakz) for a in (.6, 2.17, 3.74, 5.31)]
def ring_on_floor(k):
    """Years of the same light falling in the same place."""
    a = np.linspace(0, 2 * np.pi, 97)[:-1]; u = np.cross(RAY, [0, 0, 1]); u /= np.linalg.norm(u); v = np.cross(RAY, u); P = np.array([WIN + (u * math.cos(q) + v * math.sin(q)) * WR for q in a]); P += RAY * ((.0016 - P[:, 2]) / RAY[2])[:, None]; m = wood('bleach', [0, 0, 0xbf9560, 0xe2cba2, 0xe6d2ad][k], [0, 0, 0x8a6236, 0xbb9d6d, 0xc2a678][k], .5, along=1); mesh('bleach', P, [tuple(range(96))], m)

# ---- his ---------------------------------------------------------------------------
def dov():
    a = AGE; bx = (X0 + .02, -.98); cloth = None
    if a < 3: bed(X0 + .03, -1.02, -.35, 1.52, [.3, 1, 1][a]); table((.12, .92), 1.35, .62, .76)
    if a in (0, 1, 2): chair((.62, .16), [2.6, 2.9, 3.6][a])
    shelf(X1, .15, 1.45, 1.42, 1); shelf(X1, .15, 1.45, 1.86, 1)
    # the tree
    if a < 2:
        y = beam(y=.86); r, h = .085, .15; g = tree.pot((.06, .84, .761), r, h); lab = words('MRS ASHBY', 'label', (420, 150), px=62); e = surf(lambda u, v: (.06 + np.sin((u - .5) * 1.25 - .15) * (r * .87), .84 - np.cos((u - .5) * 1.25 - .15) * (r * .87), .761 + .045 + v * .045 + 0 * u), 16, 3, lab, True, 0, True)
        tree.grow(g, [.34, .43][a], seed=4, leaves=[46, 74][a], leaf_size=.078, trunk=.0052, clear=.42, levels=3)
        if a: tube([(.14, .86, g[2]), (.14, .86, g[2] + .36)], .003, oakz, 8)
    elif a == 2:
        g = tree.pot((.10, .86, .761), .135, .23); tree.grow(g, .95, seed=4, leaves=310, leaf_size=.088, trunk=.012, clear=.36, yellow=.42, levels=4, blossom=0); tube([(.20, .90, g[2]), (.20, .90, g[2] + .7)], .005, oakz, 8)
    else:
        lathe([(0, 0), (.27, 0), (.285, .02), (.315, .22), (.320, .42), (.305, .43), (.300, .40), (0, .39)], (.10, .72, 0), wood('barrel', 0x8d6236, 0x553617, along=2), 72); [lathe([(q, z), (q + .006, z + .002), (q + .006, z + .032), (q, z + .034)], (.10, .72, 0), iron, 72) for q, z in ((.290, .05), (.317, .33))]; lathe([(.30, .392), (.1, .41), (0, .41)], (.10, .72, 0), mat('soil', 0x3a2a1c, 1, bump=1, scale=90, color2=0x1c130c), 40)
        tree.grow((.10, .72, .40), [1.72, 1.80][a - 3], seed=[4, 4][a - 3], leaves=[3300, 2000][a - 3], leaf_size=.098, trunk=[.036, .042][a - 3], clear=.40, lemons=[30, 7][a - 3], blossom=[40, 26][a - 3], levels=5, spread=1.05, bound=((-1.0, -.25, .5), (1.15, 1.5, 2.44)))
        if a == 4:
            for s in (-1, 1): tube([(.10 + s * .315, .72 - .12, .30), (.10 + s * .36, .66, .22), (.10 + s * .36, .78, .22), (.10 + s * .315, .84, .30)], .013, rope, 10)
            tube([(.10 + .3 * math.cos(q), .72 + .30 * math.sin(q), 1.32 + .02 * math.sin(q * 3)) for q in np.linspace(0, 6.283, 40, endpoint=False)], .006, rope, 8, True)
    # what's lying about
    T = .7615
    if a == 0:
        pile((.38, .74, T, .12), 'dov', 3, 2); pen((.50, .76, T + .012), .9); plate((-.36, .80, T)); lathe([(0, .012), (.05, .012), (.055, .03), (.03, .038), (0, .034)], (-.37, .79, T + .004), mat('pie', 0xc08a48, .8, bump=1, scale=90), 7); tube([(-.30, .70, T + .022), (-.42, .69, T + .022)], .003, steel, 6); mug((-.12, .72, T), rot=.6); sheet((.62, .93, T + .001), .14, .07, words('QUARRY ROAD\nto Farrow', 'ticket', (520, 260), (214, 170, 96), (60, 24, 18), 64, 'Overpass.ttf'), (0, 0, -.35), .001, 2)
        case((-1.42, .15, .56), (0, 0, .25)); coat((X0 + .12, -1.62, 1.86), tweed, -1, 3); lathe([(0, 0), (.05, 0), (.055, .22), (.075, .25), (.02, .26), (0, .24)], (-1.05, -.62, 0), leather, 20); [box((q, -.70, .045), (.095, .27, .09), leather, .03, (0, 0, .15 * i)) for i, q in enumerate((-.94, -.80))]
    if a >= 1:
        rug(-.35, -1.05, 1.5, 2.0, [0, 0x8a4a34, 0x7d4836, 0x6d4638, 0x6d4638][a], 0x4a2c22) if a == 1 else None
        if a < 4: books(X1, .20, [0, .55, .95, .7][a], 1.42, 1, a); wireless((X1 - .12, 1.18, 1.432), -1); books(X1, [0, 1.1, .7, .25][a], 1.40, 1.86, 1, a + 5)
        if a < 4: [jar((X1 - .10, .30 + q * .13, 1.873), None if q % 2 else white, .12 + .03 * (q % 2)) for q in range([0, 3, 2, 0][a])]
    if a in (1, 2):
        pile((.42, .74, T, .10), 'dov', 4, 3 + a); pen((.56, .74, T + .014), .7); pile((-.26, .78, T, -.25), 'ines', 2, 4); mug((.68, .80, T), rot=.2)
        bucket((1.32, -.55, 0)); bucket((1.55, -.18, 0), enamel); box((1.38, -.95, .012), (.34, .34, .012), steel, .003, (0, 0, .4)); tube([(1.38, -.95, .01), (1.38, -.95, .16)], .017, oakz); o = box((1.18, -1.22, .012), (.28, .11, .003), steel, .001, (0, 0, .9)); tube([(1.12, -1.29, .015), (1.15, -1.26, .055), (1.24, -1.15, .055)], [.006, .013, .013], oakz)
        coat((X0 + .12, -1.62, 1.86), tweed, -1, 3); coat((X0 + .12, -2.15, 1.86), mat('overall', 0xd2c9b4, 1, bump=.8, scale=200, dirt=.8), -1, 8, .95, .2); ladder((1.80, -1.45))
    if a == 1: pinned((-.95, Y1 - .035, 1.52), .34, .24, words('Ceilings\nC14  C15  C22\nF3 (awful)', 'list', (560, 400), px=62, face='NothingYouCouldDo.ttf'), FW, 3)
    if a == 2:
        jar((-.50, .84, T)); tube([(-.50, .84, T + .02), (-.475, .845, T + .19)], .004, white, 8); box((-.473, .845, T + .185), (.014, .012, .03), linen, .003, (0, .12, 0)); mug((-.16, 1.10, T), enamel, 2.4); mug((.80, 1.02, T), enamel, 1.)
        for i in range(5): pinned((X0 + .008, -.25 + i * .30, 1.50 + .05 * (i % 2)), .21, .29, letter('ines' if i == 2 else 'dov', 20 + i, 13, ['Altos', 'Basses', None, 'Who has', 'Thursday'][i]), LW, i)
        frame((-.92, Y1 - .012, 1.62), .30, .36, words('Ceiling\nno. 100', 'c100', (420, 500), (226, 214, 190), px=72, face='NothingYouCouldDo.ttf'), FW)
    if a == 3:
        table((1.30, -.72), .95, .62, .76); chair((.98, -1.30), 3.7); pile((1.22, -.78, T, -1.3), 'dov', 5, 6); pen((1.18, -.62, T + .015), 1.9); mug((1.02, -.52, T), enamel, 2); mug((1.60, -.62, T), white, 2); box((1.55, -.90, T + .06), (.24, .17, .12), leather, .008); pile((1.55, -.90, T + .122, 1.57), 'ines', 1, 5); jar((1.42, -.50, T)); [tube([(1.42 + .012 * i, -.50 + .01 * (i % 3), T + .01), (1.425 + .012 * i, -.49, T + .075)], .0022, iron, 6) for i in range(-2, 3)]
        for i, (y, z, w, h) in enumerate(((-.1, 1.62, .34, .42), (.42, 1.55, .26, .32), (.80, 1.68, .30, .24), (.78, 1.36, .24, .2), (1.2, 1.55, .28, .4))): frame((X0 + .012, y, z), w, h, [words('St Agnes\nLong Ceiling\nyear 31', 'p0', (420, 520), (208, 196, 170), px=60, face='NothingYouCouldDo.ttf'), letter('ines', 31), words('Halfway!\nparty 6 pm', 'p2', (520, 420), (190, 120, 80), (250, 240, 220), 70, 'NothingYouCouldDo.ttf'), words('for Dov\nfrom Bett\nage 6', 'p3', (420, 360), px=60, face='ReenieBeanie.ttf'), letter('dov', 33, 15, 'Tenors,')][i], LW)
        chest((-1.55, .55)); tube([(-1.02, -.02, 0), (-1.10, .06, .82), (-1.12, .08, .89), (-1.19, .12, .90), (-1.22, .14, .85)], [.010, .011, .013, .014, .013], darkz); [lathe([(0, 0), (.05, 0), (.055, .03), (.03, .06), (0, .06)], (-1.75 + .5 * i, .4 + .2 * i, .62), white, 20) for i in range(2)]
        bowl((-1.45, .62, .62), 6); coat((X0 + .12, -1.62, 1.86), mat('tweed2', 0x6a665c, 1, bump=1, scale=300, sheen=.5, color2=0x45423a), -1, 5); steps((.98, .60))
    if a == 4:
        case((-.92, -.62, 0), (0, 0, .5)); coat((X0 + .12, -1.62, 1.86), mat('tweed2', 0x6a665c, 1, bump=1, scale=300, sheen=.5, color2=0x45423a), -1, 5); table((1.30, -.72), .95, .62, .76); chair((.80, -.95), 1.9); pile((1.25, -.74, T, -1.45), 'dov', 1, 6); pen((1.40, -.70, T + .004), 1.9); tube([(-.62, -.55, 0), (-.72, -.62, .82), (-.74, -.63, .89), (-.80, -.66, .90), (-.83, -.67, .85)], [.010, .011, .013, .014, .013], darkz)
        fresh = mat('fresh', 0xdfcca6, .9, bump=.3, scale=26, vary=.04)
        for i, (y, z, w, h) in enumerate(((-.1, 1.62, .38, .46), (.42, 1.55, .30, .36), (.80, 1.68, .34, .28), (.78, 1.36, .28, .24), (1.2, 1.55, .32, .44))): box((X0 + .001, y, z), (.004, w, h), fresh, 0); tube([(X0, y, z + h * .5), (X0 + .02, y, z + h * .5 + .004)], .002, iron, 6)
        lathe([(0, 0), (.042, 0), (.041, .02), (0, .02)], (1.62, -.55, T), brass, 20); steps((-.95, .75))
    if a >= 2: ring_on_floor(a)
def ladder(c): 
    for s in (-1, 1): tube([(c[0] - .28, c[1] + s * .19, 0), (c[0] + .11, c[1] + s * .16, 2.2)], .020, oakz, 8)
    for k in range(7): t = .11 + k * .125; tube([(c[0] - .28 + .39 * t, c[1] - .19 + .03 * t, 2.2 * t), (c[0] - .28 + .39 * t, c[1] + .19 - .03 * t, 2.2 * t)], .013, oak, 8)
def chest(c): x, y = c; box((x, y, .31), (.72, 1.0, .58), dark, .01); [box((x + .365, y, .13 + i * .185), (.014, .92, .165), dark, .008) for i in range(3)]; [lathe([(0, .025), (.012, .022), (.014, .014), (.006, 0)], (x + .372, y + s * .28, .13 + i * .185), brass, 16, (0, math.pi / 2, 0)) for i in range(3) for s in (-1, 1)]; box((x, y, .61), (.76, 1.05, .022), dark, .006)
def bowl(c, n): 
    lathe([(0, .0), (.06, 0), (.07, .012), (.12, .05), (.155, .09), (.15, .092), (.115, .058), (.06, .02), (0, .018)], c, enamel, 64); r = np.random.RandomState(2); lem = [(0, -.5), (.10, -.46), (.22, -.38), (.32, -.22), (.355, 0), (.33, .20), (.24, .36), (.13, .45), (.05, .55), (0, .57)]
    for i in range(n): q = i * 1.05; lathe(lem, (c[0] + .07 * math.cos(q) * (i < 5), c[1] + .07 * math.sin(q) * (i < 5), c[2] + (.075 if i < 5 else .125)), mat('peel', 0xf2c81e, .38, bump=.5, scale=260, color2=0xe0ab14), 24, tuple(r.uniform(0, 3, 3)), scale=.085)
def steps(c):
    x, y = c
    for i in range(3): box((x, y - .22 + i * .15, .2 + i * .2), (.36, .14, .022), oakx, .004)
    for s in (-1, 1): tube([(x + s * .19, y - .32, 0), (x + s * .19, y + .14, .66)], .016, oakz, 8); tube([(x + s * .19, y + .30, 0), (x + s * .19, y + .12, .66)], .013, oakz, 8)

# ---- hers ----------------------------------------------------------------------------
def tripod(c, h=1.35):
    x, y = c
    for q in (.4, 2.5, 4.6): tube([(x + .05 * math.cos(q), y + .05 * math.sin(q), h), (x + .36 * math.cos(q), y + .36 * math.sin(q), .0)], [.016, .010], oakz, 10); lathe([(0, 0), (.012, .01), (.013, .06), (0, .06)], (x + .36 * math.cos(q), y + .36 * math.sin(q), 0), brass, 12)
    lathe([(0, 0), (.07, 0), (.075, .012), (.07, .024), (.035, .03), (.035, .06), (.055, .065), (.055, .075), (0, .075)], (x, y, h), brass, 48); [tube([(x + s * .055, y, h + .07), (x + s * .06, y, h + .18)], .010, brass, 10) for s in (-1, 1)]; lathe([(0, -.13), (.020, -.13), (.022, -.09), (.016, -.085), (.017, .05), (.026, .06), (.030, .14), (.026, .14), (0, .13)], (x, y, h + .17), brass, 32, (1.25, 0, .5)); lathe([(0, 0), (.058, 0), (.060, .006), (.058, .012), (0, .012)], (x + .045, y, h + .17), steel, 48, (0, math.pi / 2, 0))
def wardrobe(x, y0, y1, half):
    d = .52; z = 1.95; cx = x - d / 2; box((x - .01, (y0 + y1) / 2, z / 2), (.02, y1 - y0, z), oakz, 0); [box((cx, y, z / 2), (d, .024, z), oakz, .003) for y in (y0, (y0 + y1) / 2, y1)]; [box((cx, (y0 + y1) / 2, q), (d, y1 - y0, .024), oak, .003) for q in (.08, z)]; tube([(cx, y0, 1.80), (cx, y1, 1.80)], .012, brass, 12)
    for i in range(5): coat((cx + .10, y0 + .07 + i * .105, 1.76), [navy, mat('grey', 0x9aa3a8, 1, bump=.8, scale=240), linen, wool, mat('green', 0x4f6350, 1, bump=.8, scale=240)][i], 1, 20 + i, .92 + .1 * (i % 3), .085)
def tubes(c, n): 
    r = np.random.RandomState(4); lathe([(0, .0), (.13, 0), (.14, .42), (.135, .42), (.125, .01)], c, wood('basket', 0xb08a52, 0x6d4f28, along=2), 40)
    for i in range(n): a = r.uniform(0, 6.28); q = r.uniform(0, .08); L = r.uniform(.6, .95); b = (c[0] + q * math.cos(a), c[1] + q * math.sin(a), c[2] + .02); tube([b, (b[0] + .10 * math.cos(a), b[1] + .10 * math.sin(a), b[2] + L)], .020, mat('paper', 0xe9dfc6, .85, vary=.03, transl=.15), 18)
def board(c, tilt=.42):
    x, y, z = c; e = bpy.data.objects.new('board', None); S.collection.objects.link(e); O = [box((0, 0, 0), (1.25, .85, .03), pale, .004), sheet((0, .0, .0165), 1.04, .74, chart(11), curl=.0008), box((0, -.18, .024), (1.15, .06, .006), pale, .002), box((-.56, -.18, .026), (.05, .26, .008), dark, .003)]; O += [cyl((sx * .50, sy * .35, .017), .008, .006, brass) for sx in (-1, 1) for sy in (-1, 1)]
    p = tube([(-.09, 0, 0), (.09, 0, 0)], .0036, red, 6); p.location = (.2, -.10, .026); p.rotation_euler = (0, 0, .7); O.append(p)
    for o in O: o.parent = e
    e.location = c; e.rotation_euler = (tilt, 0, 0)
    for s in (-1, 1): tube([(x + s * .5, y - .33, 0), (x + s * .5, y + .30, z + .1)], .020, oakz, 10); tube([(x + s * .5, y + .36, 0), (x + s * .5, y - .28, z - .13)], .020, oakz, 10)
    tube([(x - .5, y, .36), (x + .5, y, .36)], .016, oakx, 10)
def ines():
    a = AGE; T = .7615; bed(X0 + .03, -1.02, -.35, 1.52, [.15, .3, .3][a])
    coat((X0 + .12, -1.62, 1.86), navy, -1, 13); scarf((X0 + .10, -2.15, 1.80), -1)
    shelf(X1, .70, 1.5, 1.42, 1); shelf(X1, .70, 1.5, 1.86, 1); books(X1, .74, [1.1, 1.3, 1.1][a], 1.42, 1, 60); books(X1, .74, [.85, 1.45, 1.46][a], 1.86, 1, 61)
    if a == 0:
        wardrobe(X1, -1.95, -.80, True); table((.02, .92), 1.25, .62, .76); chair((.50, .12), 2.8); chair((-.48, .22), 3.5); pile((.02, .78, T, .06), 'dov', 2, 9); plate((.34, .86, T)); mug((-.30, .84, T), rot=2.); sheet((-.12, 1.03, T + .001), .21, .29, words('1\n3\n9\n27\n81\n243', 'threes', (420, 580), (238, 234, 220), px=70), (0, 0, .2), .001, 3); pen((.17, .73, T + .003), 1.2); case((-1.0, -.75, 0), (0, 0, 1.4), m=mat('bluecase', 0x33485c, .5, bump=.5, scale=90)); tubes((1.55, 1.20, 0), 5)
    if a == 1:
        board((.02, .62, .98)); stool((.30, -.32), .62); tripod((1.35, -.35)); tubes((1.62, .75, 0), 9); tubes((-1.72, -.72, 0), 7); rug(-.1, -1.0, 1.9, 1.3, 0x35506a, 0x1d2c3e)
        P = [(X0 + .008, .02 + i * .52, 1.30 + .62 * j, LW) for j in range(2) for i in range(3)] + [(X1 - .008, -2.75 + .56 * i, 1.72, RW) for i in range(3)] + [(-1.28, Y1 - .008, 1.62, FW)]
        for i, (x, y, z, r) in enumerate(P): pinned((x, y, z - (.12 if i > 8 else 0)), .50, .36, chart(i + 1), r, i)
        chest((1.55, -1.55)); mug((1.45, -1.35, .622), rot=1); pile((1.55, -1.75, .622, 1.5), 'dov', 6, 3)
    if a == 2:
        table((.02, .92), 1.25, .62, .76); chair((.56, .10), 2.4); box((-.30, .90, T + .09), (.26, .34, .18), mat('card', 0x9c7b52, .9, bump=.3, scale=60, dirt=.4), .004); box((-.30, .728, T + .10), (.16, .004, .05), words('Sundays', 'sundays', (420, 130), px=80), 0); pile((.10, .74, T, .1), 'ines', 3, 5); pen((.24, .76, T + .012), .8); mug((.44, .92, T), enamel, 1.); chest((1.55, -1.55)); tripod((1.50, .35)); pinned((X0 + .008, .55, 1.62), .62, .45, chart(11), LW, 3); rug(1.0, -.9, .1, .1, 0x35506a, 0x1d2c3e)
        n = 0; r = np.random.RandomState(3)                    # two hundred and ninety, in order
        for j in range(14):
            for i in range(17):
                x, y = -1.20 + i * .150 + r.normal(0, .006), .42 - j * .213 + r.normal(0, .006)
                if (x > .30 and y > -.05 and x < .85) or (x > 1.05 and y < -.95) or (x > 1.10 and y > -.10) or n >= 290: continue
                sheet((x, y, .002 + .001 * r.rand()), .135, .19, letter('dov', 40 + (i * 7 + j * 3) % 24), (0, 0, r.normal(0, .05)), .0022, n); n += 1
        for i in range(12): pinned((X0 + .008, -.95 - (i % 6) * .17, 1.25 + .26 * (i // 6)), .135, .19, letter('dov', 40 + i), LW, i)
        lathe([(0, 0), (.05, 0), (.075, .10), (.06, .17), (.066, .19), (.060, .19), (.055, .17), (0, .02)], (1.60, -1.35, .622), white, 48); [tube([(1.60, -1.35, .66), (1.60 + .05 * math.cos(q), -1.35 + .05 * math.sin(q), .95), (1.60 + .16 * math.cos(q), -1.35 + .16 * math.sin(q), 1.13)], [.003, .0025, .001], mat('stem', 0x55753a, .6), 6) for q in np.arange(0, 6.2, .7)]
        ring_on_floor(2)

room(); dov() if DOV else ines()

# ---- light, eye, render ------------------------------------------------------------------
def kelvin(T):
    lam = np.arange(380, 781, 5) * 1e-3; B = 1 / lam ** 5 / (np.exp(14388 / lam / T) - 1); g = lambda x, m, a, b: np.exp(-.5 * ((x - m) / np.where(x < m, a, b)) ** 2)
    X = (B * (1.056 * g(lam, .5998, .0379, .0310) + .362 * g(lam, .4420, .0160, .0267) - .065 * g(lam, .5011, .0204, .0262))).sum(); Y = (B * (.821 * g(lam, .5688, .0469, .0405) + .286 * g(lam, .5309, .0163, .0311))).sum(); Z = (B * (1.217 * g(lam, .4370, .0118, .0360) + .681 * g(lam, .4590, .0260, .0138))).sum()
    c = np.array([[3.2406, -1.5372, -.4986], [-.9689, 1.8758, .0415], [.0557, -.2040, 1.0570]]) @ np.array([X, Y, Z]); c = np.clip(c, 0, None); return c / (c @ [.2126, .7152, .0722])
L = bpy.data.lights.new('ahead', 'SUN'); L.energy = 60; L.angle = math.radians(.12); L.color = kelvin(2932 if DOV else 8796); o = bpy.data.objects.new('ahead', L); S.collection.objects.link(o); o.rotation_euler = Vector(-RAY).to_track_quat('Z', 'Y').to_euler()
S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
cam = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cam); S.collection.objects.link(c); c.location = EYE; c.rotation_euler = (math.pi / 2, 0, 0); S.camera = c
S.render.engine = 'CYCLES'; cy = S.cycles; cy.device = 'CPU'; cy.samples = A.samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 10; cy.diffuse_bounces = 7; cy.glossy_bounces = 4; cy.sample_clamp_indirect = 8; cy.caustics_reflective = False; cy.caustics_refractive = False; cy.blur_glossy = 1; cy.use_light_tree = False
if A.flat: cam.angle = math.radians(84); S.render.resolution_x, S.render.resolution_y = A.width, int(A.width * .66); c.rotation_euler = (math.pi / 2 - .14, 0, 0)
else:
    cam.type = 'PANO'; P = cam if hasattr(cam, 'panorama_type') else cam.cycles; P.panorama_type = 'EQUIRECTANGULAR'; P.longitude_min, P.longitude_max, P.latitude_min, P.latitude_max = [math.radians(q) for q in (-105, 105, -74, 66)]; S.render.resolution_x, S.render.resolution_y = A.width, int(A.width * 140 / 210)
S.render.resolution_percentage = 100; S.view_layers[0].use_pass_z = True; S.render.film_transparent = False
f = S.render.image_settings; 
if hasattr(f, 'media_type'): f.media_type = 'MULTI_LAYER_IMAGE'
f.file_format = 'OPEN_EXR_MULTILAYER'; f.color_depth = '32'; f.exr_codec = 'ZIP'; S.render.filepath = os.path.join(A.out, A.state + '.exr'); S.render.use_persistent_data = False
import time; t = time.time(); bpy.ops.render.render(write_still=True); print('rendered', A.state, round(time.time() - t), 's')
