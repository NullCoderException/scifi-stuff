"""Farrow Halt: the platform, the bench, the stationmaster, the two people who meet there, and the ships.

    python mail/tools/halt.py out_dir

Blender axes: x right, y toward the bay, z up; the platform's surface is z = 0 and the eye stands near the origin.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from kit import *
import kit, tree
OUT = sys.argv[1]; kit.reset(); rnd = np.random.RandomState(2); G = {}
def group(name, f, *a):
    old = set(bpy.data.objects); f(*a); G[name] = [o for o in bpy.data.objects if o not in old and o.type == 'MESH']

stone = [mat(f'stone{i}', c, .85, bump=.3) for i, c in enumerate((0x9b968b, 0x8d887e, 0xa7a196, 0x938f88, 0x857f74))]; edge = mat('edge', 0xd9d2bd, .7); iron = mat('iron', 0x25302c, .5, .4); oak = mat('oak', 0x8a6238, .55); red = mat('postred', 0xa8261c, .32); black = mat('black', 0x141414, .35); brass = mat('brass', 0xc99a45, .3, 1); straw = mat('straw', 0xc9a55c, .9); cream = mat('cream', 0xeae1c8, .6); green = mat('green', 0x1f4a3c, .45); glow = mat('glow', 0xffd9a0, .4, emit=6)

def deck():
    y = -9.0
    while y < 34:                                                       # flagstones
        d = rnd.uniform(.75, 1.15); x = -4.2
        while x < 3.0: w = min(rnd.uniform(.8, 1.5), 3.0 - x); w = 3.0 - x if 3.0 - x - w < .4 else w; box((x + w / 2, y + d / 2, -.1 + rnd.uniform(-.006, .006)), (w - .014, d - .014, .2), stone[rnd.randint(5)], .012); x += w
        y += d
    for i in range(43): box((3.35, -8.5 + i, -.095), (.66, .985, .2), edge, .015)
    box((-.4, 12.5, -.75), (8.2, 43, 1.1), stone[1], .05)
    for i in range(8):
        for x in (-3.6, 2.8): lathe([(1.3, -52), (.62, -6), (.62, -1.2), (.95, -.9)], (x, -6 + i * 5.4, 0), stone[4], 16)
    for i in range(24): y = -8.6 + i * 1.8; tube([(-4.0, y, 0), (-4.0, y, 1.02)], .028, iron, 8)   # railing on the left
    for z in (.35, .70, 1.02): tube([(-4.0, -8.6, z), (-4.0, 33, z)], .024 if z > 1 else .014, iron, 8)
    for i in range(3): box((-1.2, 34.2 + i * .34, -.18 - i * .19), (3, .34, .18), stone[2], .01)
def lamps():
    for y in (1.9, 14.5, 24.4):
        x = -3.55; lathe([(.15, 0), (.15, .12), (.09, .2), (.055, .5), (.05, 2.9), (.075, 2.95), (.075, 3.02), (.03, 3.06)], (x, y, 0), iron, 20); tube([(x, y, 3.0), (x, y, 3.25), (x + .15, y, 3.42), (x + .42, y, 3.44), (x + .5, y, 3.36)], .022, iron, 8); lathe([(.02, .08), (.09, .06), (.21, -.02), (.215, -.04), (.20, -.03)], (x + .5, y, 3.30), iron, 28)
def bulbs():
    for y in (1.9, 14.5, 24.4): lathe([(0, -.07), (.05, -.055), (.07, 0), (.05, .05), (0, .06)], (-3.05, y, 3.25), glow, 16)
def bench():
    e = [(-.62), (.62)]; X, Y = -1.15, 3.9
    for s in e:
        tube([(X + s * 1.28, Y + .28, .0), (X + s * 1.28, Y + .24, .25), (X + s * 1.28, Y + .22, .43), (X + s * 1.28, Y - .22, .41)], .026, iron, 10); tube([(X + s * 1.28, Y - .34, 0), (X + s * 1.28, Y - .24, .28), (X + s * 1.28, Y - .24, .45), (X + s * 1.28, Y - .36, .92)], .026, iron, 10)
        tube([(X + s * 1.28, Y - .29, .66), (X + s * 1.28, Y - .05, .70), (X + s * 1.28, Y + .20, .66), (X + s * 1.28, Y + .24, .56), (X + s * 1.28, Y + .22, .43)], .02, iron, 10)
    for i in range(5): box((X, Y - .19 + i * .10, .455), (1.86, .082, .028), oak, .006)
    for i in range(4): box((X, Y - .275 - i * .030, .56 + i * .105), (1.86, .026, .082), oak, .006, (.27, 0, 0))
def sign():
    x, y = -2.75, 8.6
    for s in (-1, 1): box((x + s * 1.05, y, 1.25), (.09, .09, 2.5), green, .01); lathe([(.06, 0), (.07, .03), (.03, .09), (.045, .13), (0, .18)], (x + s * 1.05, y, 2.5), green, 16)
    box((x, y, 2.05), (2.0, .06, .56), green, .008); box((x, y, 1.18), (1.5, .05, .82), green, .008)
def master():
    lathe([(0, .10), (.26, .10), (.27, .13), (.27, .24), (.235, .26), (.23, .30), (.23, 1.10), (.27, 1.12), (.275, 1.19), (.255, 1.22), (.20, 1.30), (.10, 1.35), (0, 1.36)], (0, 0, 0), red, 48); lathe([(.272, .10), (.274, .12), (.274, .22), (.272, .24)], (0, 0, 0), black, 48)
    lathe([(0, .015), (.055, .012), (.06, 0)], (0, .228, .98), glow, 24, (-math.pi / 2, 0, 0)); lathe([(.06, 0), (.072, .01), (.068, .022), (.058, .018)], (0, .225, .98), brass, 28, (-math.pi / 2, 0, 0)); box((0, .234, .80), (.24, .012, .022), black, .003); box((0, .23, .62), (.17, .010, .10), cream, .003)
    lathe([(0, .11), (.17, .11), (.20, .10), (.205, .03), (.21, 0), (0, 0)], (0, 0, 1.355), black, 40); lathe([(.206, .008), (.213, .01), (.213, .035), (.206, .037)], (0, 0, 1.355), brass, 40); surf(lambda u, v: ((.19 + .10 * v) * np.cos(math.pi * (.18 + .64 * u)), (.19 + .11 * v) * np.sin(math.pi * (.18 + .64 * u)), 1.365 - .035 * v), 20, 4, black, True, .008)
    for s in (-1, 1):
        for q in (-1, 1): lathe([(0, 0), (.05, .01), (.055, .05), (.05, .09), (0, .1)], (s * .14 - .05 * s, q * .13, .052), black, 20, (0, s * math.pi / 2, 0))
    for s, h in ((-1, .74), (1, .98)): tube([(s * .24, .02, .92), (s * .37, .10, (h + .92) / 2 - .10), (s * .16, .33, h), (.02, .40, h + .02)], .017, black, 10)
def broom():                                                         # pivots about its own middle
    tube([(0, 0, .52), (0, 0, -.62)], .013, oak, 10); lathe([(.02, 0), (.045, -.05), (.05, -.08)], (0, 0, -.60), brass, 16)
    for i in range(130): a, r = rnd.uniform(0, 6.28), rnd.uniform(0, .045) ; tube([(r * math.cos(a), r * math.sin(a), -.64), (r * 1.6 * math.cos(a), r * 1.6 * math.sin(a), -.80), (r * 3.4 * math.cos(a), r * 3.0 * math.sin(a), -.965 + rnd.uniform(-.02, .02))], .0026, straw, 4)

# ---- people, from behind and at a distance ------------------------------------------------
def body(prof, m, fold=0, seed=0, n=72):
    """Cross-sections: (z, half width, half depth, y offset, squareness)."""
    P = np.array(prof, float); r = np.random.RandomState(seed); f = r.uniform(0, 6, 3); t = np.linspace(0, 1, len(P)); 
    def fn(u, v):
        q = [np.interp(v, t, P[:, i]) for i in range(5)]; a = u * 2 * np.pi; c, s = np.cos(a), np.sin(a); k = 1 / (np.abs(c) ** q[4] + np.abs(s) ** q[4]) ** (1 / q[4]); w = 1 + fold * v ** 1.5 * (.6 * np.sin(a * 7 + f[0]) + .4 * np.sin(a * 12 + f[1] + v * 3)) + .012 * np.sin(v * 23 + a * 2 + f[2])
        return c * k * q[1] * w, s * k * q[2] * w + q[3], q[0]
    return surf(fn, n, 70, m, True)
def hair(c, col, bun):
    m = mat('hair%x' % col, col, .6); strand = lambda a: 1 + .02 * np.sin(a * 31) + .012 * np.sin(a * 57 + 1)
    surf(lambda u, v: (c[0] + .083 * np.sin(v * 2.35) * np.cos(u * 6.2832) * strand(u * 6.28), c[1] - .012 + .103 * np.sin(v * 2.35) * np.sin(u * 6.2832) * strand(u * 6.28) - .02 * v, c[2] + .02 + .125 * np.cos(v * 2.35)), 140, 40, m)
    if bun: surf(lambda u, v: (c[0] + .046 * np.sin(v * np.pi) * np.cos(u * 6.2832) * (1 + .06 * np.sin(u * 19 + v * 9)), c[1] - .115 + .036 * np.sin(v * np.pi) * np.sin(u * 6.2832), c[2] + .025 + .045 * np.cos(v * np.pi)), 60, 24, m)
skin = mat('skin', 0xb98a6a, .6); coat_n = mat('navycoat', 0x27324c, .95); scarf_r = mat('scarf', 0xb0301f, .95); tweed = mat('tweedcoat', 0x6e634e, 1); trouser = mat('trouser', 0x2e2b28, .95); shoe = mat('shoe', 0x1a1512, .4)
def ines():                                                          # on the bench, looking at the bay (+y)
    X, Y = -.72, 3.86
    b = body([(.93, .055, .055, -.02, 2), (.90, .085, .075, -.02, 2), (.86, .165, .095, -.015, 2.2), (.80, .205, .115, -.01, 2.4), (.66, .205, .125, 0, 2.5), (.52, .20, .135, .01, 2.6), (.40, .215, .15, .02, 2.8), (.33, .235, .17, .03, 3)], coat_n, .02, 1); b.location = (X, Y - .03, .13)
    lap = surf(lambda u, v: (X + np.cos(u * np.pi) * (.215 + .03 * v), Y + .02 + v * .50, .475 + np.sin(u * np.pi) * (.135 - .03 * v) + .006 * np.sin(u * 20)), 40, 24, coat_n); surf(lambda u, v: (X + np.cos(u * np.pi) * (.24 + .04 * v), Y + .52 - .015 * v + .05 * np.sin(u * np.pi), .56 - v * .30 - .07 * np.cos(u * np.pi * 2) * (1 - v)), 40, 20, coat_n)
    for s in (-1, 1): tube([(X + s * .185, Y - .04, .935), (X + s * .235, Y + .00, .85), (X + s * .255, Y + .03, .70), (X + s * .20, Y + .20, .635), (X + s * .07, Y + .30, .64)], [.055, .060, .056, .050, .043], coat_n, 20); tube([(X + s * .09, Y + .50, .32), (X + s * .09, Y + .52, .06)], .038, trouser, 14); box((X + s * .09, Y + .57, .04), (.085, .24, .08), shoe, .02)
    lathe([(0, 0), (.052, 0), (.050, .12), (0, .12)], (X, Y - .045, 1.03), skin, 20); lathe([(0, -.12), (.05, -.10), (.075, -.03), (.078, .04), (.06, .10), (0, .12)], (X, Y - .03, 1.21), skin, 32); hair((X, Y - .03, 1.21), 0x8d8a86, True)
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    for k, (z, r, w) in enumerate(((1.045, .098, .034), (1.085, .088, .032), (1.065, .102, .030))): tube([(X + r * math.cos(q), Y - .04 + r * .9 * math.sin(q), z + .012 * math.sin(q * 2 + k)) for q in a], w, scarf_r, 14, True)
    surf(lambda u, v: (X + .06 + (u - .5) * .15 + .01 * np.sin(v * 7), Y - .165 - .035 * np.sin(v * 2.4) - .02 * np.cos(u * 7), 1.06 - v * .52), 16, 30, scarf_r, True, .012)
def dov():                                                           # standing in the doorway, facing -x, next to the tree
    b = body([(1.44, .05, .05, 0, 2), (1.41, .09, .075, 0, 2), (1.36, .175, .10, 0, 2.2), (1.28, .215, .12, .005, 2.4), (1.10, .215, .135, .01, 2.4), (.95, .205, .135, .01, 2.4), (.70, .225, .15, .01, 2.5), (.52, .245, .165, .01, 2.6)], tweed, .05, 3); o = [b]
    for s in (-1, 1): tube([(s * .19, 0, 1.36), (s * .255, .01, 1.22), (s * .285, .02, 1.02), (s * .29, .10, .84)] if s < 0 else [(s * .19, 0, 1.36), (s * .27, .03, 1.24), (s * .36, .12, 1.10), (s * .47, .20, 1.06)], [.056, .060, .052, .042], tweed, 18); tube([(s * .10, 0, .60), (s * .105, .01, .30), (s * .11, 0, .06)], [.085, .07, .06], trouser, 16); box((s * .11, .05, .04), (.10, .28, .08), shoe, .025)
    lathe([(0, 0), (.052, 0), (.050, .12), (0, .12)], (0, 0, 1.41), skin, 20); lathe([(0, -.12), (.05, -.10), (.075, -.03), (.080, .04), (.06, .10), (0, .12)], (0, .015, 1.60), skin, 32); hair((0, .005, 1.60), 0xd9d5cc, False)
    tube([(-.29, .12, 0), (-.29, .12, .80), (-.29, .08, .86), (-.29, 0, .86), (-.29, -.03, .82)], [.010, .012, .013, .013, .012], oak, 10)
def lemon():
    lathe([(0, 0), (.27, 0), (.285, .02), (.315, .22), (.320, .42), (.305, .43), (.300, .40), (0, .39)], (0, 0, .10), oak, 40); [lathe([(q, z), (q + .006, z + .002), (q + .006, z + .032), (q, z + .034)], (0, 0, .10), iron, 40) for q, z in ((.290, .05), (.317, .33))]
    tree.grow((0, 0, .50), 1.75, seed=4, leaves=1500, leaf_size=.105, trunk=.040, clear=.40, lemons=11, blossom=0, levels=4, spread=1.05, bound=((-.75, -.75, .5), (.75, .75, 2.5)))
    box((0, 0, .07), (.62, .62, .035), iron, .006); [lathe([(0, 0), (.055, 0), (.06, .02), (.055, .04), (0, .04)], (sx * .24, sy * .24 - .02, .06), black, 16, (math.pi / 2, 0, 0)) for sx in (-1, 1) for sy in (-1, 1)]

# ---- a ship: ninety metres, bow toward +y, door on its left side at the platform -------------------
hull = mat('hull', 0x6b7176, .5, .5); hull2 = mat('hull2', 0x4b5157, .5, .5); lit = mat('lit', 0xffc27a, .4, emit=5); trim = mat('trim', 0xb9874a, .35, .9)
def ship():
    R, L = 7.4, 92.; prof = lambda t: R * np.clip(1 - np.abs(t * 2 - 1.06) ** 3.4 * .98, .0, 1) ** .55
    cy, cz, cx = 6., 2.2, 0.
    def shell(u, v): a = u * 2 * np.pi; r = prof(v); k = 1 + .010 * (np.abs(((v * 46) % 1) - .5) < .05); return cx + np.sin(a) * r * k, cy + (v - .5) * L, cz + np.cos(a) * r * k * .92
    o = surf(shell, 120, 240, hull, True); 
    for v in np.linspace(.08, .92, 15): r = float(prof(v)); tube([(math.sin(a) * (r + .05), cy + (v - .5) * L, cz + math.cos(a) * (r + .05) * .92) for a in np.linspace(0, 6.2832, 90, endpoint=False)], .13, hull2, 8, True)
    for z, n in ((3.6, 58), (-.1, 58), (6.3, 40)):
        for i in range(n):
            v = .1 + .80 * i / (n - 1); r = float(prof(v)); c = (z - cz) / .92 / r
            if abs(c) > .93: continue
            y = cy + (v - .5) * L
            if abs(y - 6.2) < 1.8 and z < 4: continue
            a = -math.acos(c); p = (math.sin(a) * (r + .03), y, z); lathe([(0, .02), (.23, .02), (.25, 0)], p, lit if rnd.rand() < .78 else black, 18, (0, -(math.pi / 2 - math.asin(c)) , 0)); lathe([(.25, 0), (.33, .05), (.31, .10), (.25, .08)], p, trim, 18, (0, -(math.pi / 2 - math.asin(c)), 0))
    r = float(prof(.98)); lathe([(0, .5), (1.2, .3), (2.2, -.6), (2.3, -1.4)], (0, cy + L * .5 - 2.2, cz), trim, 48, (-math.pi / 2, 0, 0))
    for q in range(3): a = q / 3 * 6.283 + .5; lathe([(.3, 0), (1.5, .2), (1.7, 2.4), (1.2, 4.5), (0, 5)], (math.sin(a) * 2.8, cy - L * .5 - 1.2, cz + math.cos(a) * 2.8), hull2, 32, (-math.pi / 2, 0, 0))
def door():                                                          # frame, sill and the lit room behind
    x = -7.42; y = 6.2
    for s in (-1, 1): box((x + .26, y + s * 1.02, 1.42), (1.12, .16, 2.9), trim, .03)                 # deep, because the hull curves away from the post near the ground
    box((x - .05, y, 2.92), (.5, 2.2, .16), trim, .03); box((x - .35, y, -.02), (1.5, 1.9, .06), trim, .01)
def inside():                                                        # the first yard of a corridor. Its floor starts where the sill ends and sits 6 mm lower, or the two flicker
    y0, y1, z1, x0, x1 = 5.25, 7.15, 2.85, -7.35, -3.6; box(((-7.04 + x1) / 2, 6.2, -.026), (x1 + 7.04, 1.9, .06), oak, 0); box(((x0 + x1) / 2, 6.2, z1 + .02), (x1 - x0, 1.9, .04), cream, 0); box((x1, 6.2, 1.42), (.04, 1.9, z1), cream, 0)
    for y in (y0, y1): box(((x0 + x1) / 2, y, 1.42), (x1 - x0, .04, z1), cream, 0); box(((x0 + x1) / 2, y + (.03 if y == y0 else -.03), .5), (x1 - x0, .02, 1.0), green, .004); box(((x0 + x1) / 2, y + (.05 if y == y0 else -.05), 1.02), (x1 - x0, .05, .05), oak, .004)
    lathe([(0, .10), (.16, .08), (.20, 0)], (-5.0, 6.2, z1 - .02), glow, 24, (math.pi, 0, 0)); box((x1 - .04, 6.2, 1.05), (.05, .9, 2.1), oak, .01); lathe([(0, .03), (.20, .025), (.22, 0)], (x1 - .07, 6.2, 1.55), glow, 28, (0, -math.pi / 2, 0))

for n, f in dict(deck=deck, lamps=lamps, bulbs=bulbs, bench=bench, sign=sign, master=master, broom=broom, ines=ines, dov=dov, lemon=lemon, ship=ship, door=door, inside=inside).items(): group(n, f)
bpy.context.view_layer.update()
write = {}; kit.D = 1
A = {k: G[k] for k in ('deck', 'lamps', 'bulbs', 'bench', 'sign', 'ines')}; out = bake_mesh(A, rays=40)
for k in ('master', 'broom', 'dov', 'lemon', 'ship', 'door', 'inside'): out.update(bake_mesh({k: G[k]}, rays=24, reach=3 if k in ('ship', 'door') else 1.2))
write_mesh(out, os.path.join(OUT, 'halt'))
