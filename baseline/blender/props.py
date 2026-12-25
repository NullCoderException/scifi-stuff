"""Furniture and kitchen things, each a function that builds at the local origin, front facing -y."""
from kit import *
def panel_door(r, w, h, tint, mat='paintmetal', knob=1, glass=False):
    """a cabinet front, face on y=0, origin at bottom left"""
    r.box((w / 2, .010, h / 2), (w - .006, .020, h - .006), mat, tint, .004); r.box((w / 2, -.004, h / 2), (w - .10, .010, h - .10), mat, tint, .006)
    if knob: r.lathe_at((w - .035 if knob > 0 else .035, -.012, h * .82), [(0, 0), (.006, 0), (.006, .012), (.013, .018), (.012, .028), (0, .031)], 'brass', rot=(pi / 2, 'X'))
def lathe_at(self, c, prof, mat, tint=(1, 1, 1), n=20, rot=None, light=None, angle=.7, **k):
    with self.at(T(*c), Rot(*rot) if rot else Matrix()): return self.lathe(prof, mat, tint, n=n, light=light, angle=angle, **k)
Room.lathe_at = lathe_at
def counter(r, L, tint, top='travertine', toptint='#e8ddc8', h=.90, d=.60, n=3, drawers=True):
    """along +x from the origin, back at y=d"""
    r.box((L / 2, d / 2 + .03, .05), (L, d - .08, .10), 'soot', bevel=0); r.box((L / 2, d / 2, h / 2 + .03), (L, d, h - .10), 'paintmetal', tint, .004); r.box((L / 2, d / 2 - .012, h + .002), (L + .02, d + .03, .04), top, toptint, .008); w = L / n
    for i in range(n):
        with r.at(T(i * w, -.004, .11)): panel_door(r, w, .58 if drawers else .76, tint, knob=1 if i % 2 else -1)
        if drawers:
            with r.at(T(i * w, -.004, .70)): panel_door(r, w, .17, tint, knob=0); r.tube([(w / 2 - .04, -.012, .09), (w / 2 - .035, -.03, .088), (w / 2 + .035, -.03, .088), (w / 2 + .04, -.012, .09)], .004, 'brass', n=6)
def chair(r, tint, seat='#d8b27a'):
    for sx in (-1, 1):
        r.tube([(sx * .17, -.17, 0), (sx * .16, -.16, .45)], .015, 'paintmetal', tint, n=10); r.tube([(sx * .18, .20, 0), (sx * .165, .17, .45), (sx * .165, .20, .70), (sx * .16, .235, .90)], .015, 'paintmetal', tint, n=10); r.tube([(sx * .168, -.165, .2), (sx * .172, .185, .2)], .009, 'paintmetal', tint, n=8)
    r.box((0, 0, .455), (.40, .40, .03), 'oak', seat, .012); r.tube([(-.168, -.165, .24), (.168, -.165, .24)], .009, 'paintmetal', tint, n=8)
    r.box((0, .232, .86), (.36, .018, .09), 'paintmetal', tint, .008); r.box((0, .207, .70), (.33, .014, .05), 'paintmetal', tint, .006)
def table(r, w, d, h, top, tint, leg='paintmetal', legt='#efe6d2'):
    r.box((0, 0, h - .015), (w, d, .03), top, tint, .008, grain='long'); r.box((0, 0, h - .07), (w - .12, d - .12, .08), leg, legt, .004)
    for a in (-1, 1):
        for b in (-1, 1): r.box((a * (w / 2 - .07), b * (d / 2 - .07), (h - .03) / 2), (.05, .05, h - .03), leg, legt, .006, taper=1.0)
def mug(r, tint, k=1.0): r.lathe([(0, 0), (.034 * k, 0), (.038 * k, .004), (.040 * k, .088 * k), (.037 * k, .088 * k), (.034 * k, .01), (0, .01)], 'glaze', tint, n=20); r.tube([(.038 * k, 0, .072 * k), (.062 * k, 0, .068 * k), (.066 * k, 0, .045 * k), (.055 * k, 0, .024 * k), (.037 * k, 0, .02 * k)], .005 * k, 'glaze', tint, n=8)
def plate_(r, R_=.11, tint='#f4efe4'): r.lathe([(0, 0), (R_ * .55, 0), (R_ * .62, .004), (R_, .014), (R_, .018), (R_ * .6, .009), (0, .007)], 'glaze', tint, n=32)
def kettle(r, tint=None):
    m = ('chrome', '#ffffff') if not tint else ('glaze', tint); r.lathe([(0, 0), (.095, 0), (.108, .012), (.112, .04), (.100, .095), (.070, .135), (.045, .148), (.045, .152), (0, .160)], *m, n=36); r.lathe_at((0, 0, .158), [(0, 0), (.006, 0), (.007, .008), (.015, .016), (.012, .028), (0, .032)], 'soot', n=14)
    r.tube([(.085, 0, .055), (.125, 0, .085), (.150, 0, .125), (.168, 0, .150)], lambda t: .022 - .010 * t, *m, n=14); r.tube([(.075 * cos(t), 0, .125 + .12 * sin(t)) for t in [pi * k / 18 for k in range(19)]], .008, 'walnut', '#5a3a2a', n=10)
def toaster(r):
    """two slots along x; the lever is on the right end"""
    r.box((0, 0, .095), (.27, .155, .15), 'chrome', '#ffffff', .040, seg=6)
    for s in (-1, 1): r.box((s * .137, 0, .09), (.014, .145, .145), 'glaze', '#c23a30', .006); r.box((0, s * .028, .171), (.20, .024, .004), 'soot', '#30201a', 0)
    for a in (-1, 1):
        for b in (-1, 1): r.lathe_at((a * .10, b * .05, 0), [(0, 0), (.012, 0), (.010, .022), (0, .022)], 'soot', n=10)
    r.box((.150, 0, .10), (.012, .022, .09), 'soot', bevel=.003)
def slice_(r):
    """a slice of bread, standing up in the xz plane"""
    o = [(-.052, 0), (.052, 0)] + [(.052, .062)] + [(.052 * 1.12 * cos(a) , .075 + .026 * sin(a)) for a in [pi * k / 14 for k in range(15)]] + [(-.052, .062)]
    with r.at(T(0, -.006, 0)): r.plate(o, [], .012, 'cloth', '#c98a48', .003)
def pendant(r, tint, drop=.8, group='bulb', R_=.17):
    r.tube([(0, 0, drop), (0, 0, .16)], .004, 'soot', n=6); r.lathe([(R_, 0), (R_ + .004, .002), (R_ * .85, .05), (R_ * .45, .11), (.03, .135), (.022, .17), (0, .17)], 'paintmetal', tint, n=36, solid=False); r.lathe([(.022, .165), (.028, .13), (R_ * .43, .106), (R_ * .82, .048), (R_ - .004, .002)], 'glaze', '#fff6e0', n=36, solid=False); r.lathe([(0, .005), (.026, .018), (.034, .045), (.026, .075), (.014, .10), (0, .10)], 'glaze', '#ffd9a0', n=16, light=group)
def frame(r, w, h, d=.03, b=.04, mat='brass', tint='#ffffff'):
    r.plate([(-w / 2 - b, -h / 2 - b), (w / 2 + b, -h / 2 - b), (w / 2 + b, h / 2 + b), (-w / 2 - b, h / 2 + b)], [[(-w / 2, -h / 2), (-w / 2, h / 2), (w / 2, h / 2), (w / 2, -h / 2)]], d, mat, tint, .006)
def books(r, L, seed=1, h=.24, cols=('#7a3a2e', '#2f4a5c', '#b08a3a', '#4a5a3a', '#d8c8a0', '#5a2f44', '#20363a')):
    q = random.Random(seed); x = 0
    while x < L - .05:
        w = q.uniform(.016, .045); k = h * q.uniform(.72, 1); d = q.uniform(.13, .17); r.box((x + w / 2, d / 2 - .01, k / 2), (w - .002, d, k), 'cloth', q.choice(cols), .003); x += w
def curtain(r, w, h, tint, folds=9, seed=0, mat='cloth'):
    """hangs from z=h, gathered; centred on x"""
    r.grid(lambda u, v: ((u - .5) * w * (1 - .10 * sin(pi * v)), .022 * sin(u * folds * 2 * pi + seed) * (1 - .35 * v) + .008 * sin(u * 23 + v * 5), v * h), folds * 8, 10, mat, tint, uv=lambda u, v: (u * w * 1.6, v * h), smooth=True)
def bed(r, w=1.0, L=2.0, quilt=None, seed=2):
    q = random.Random(seed)
    for s in (-1, 1): r.tube([(s * w / 2, L / 2, 0), (s * w / 2, L / 2, 1.05)], .02, 'brass', n=12); r.tube([(s * w / 2, -L / 2, 0), (s * w / 2, -L / 2, .72)], .02, 'brass', n=12); r.box((s * (w / 2 - .02), 0, .30), (.04, L, .08), 'brass', bevel=.006); [r.lathe_at((s * w / 2, y, z), [(0, 0), (.02, .004), (.030, .026), (.02, .05), (0, .056)], 'brass', n=16) for y, z in ((L / 2, 1.05), (-L / 2, .72))]
    for y, z in ((L / 2, .98), (L / 2, .55), (-L / 2, .66), (-L / 2, .40)): r.tube([(-w / 2, y, z), (w / 2, y, z)], .012, 'brass', n=10)
    for k in range(1, 7): x = -w / 2 + w * k / 7; r.tube([(x, L / 2, .55), (x, L / 2, .98)], .007, 'brass', n=8); r.tube([(x, -L / 2, .40), (x, -L / 2, .66)], .007, 'brass', n=8)
    r.box((0, 0, .42), (w - .06, L - .06, .20), 'cloth', '#efe9dc', .05, seg=4)
    for x in ((-.22, .22) if w > 1.2 else (0,)): r.box((x, L / 2 - .27, .585), (.56, .36, .14), 'cloth', '#fbf7ee', .06, seg=5)
