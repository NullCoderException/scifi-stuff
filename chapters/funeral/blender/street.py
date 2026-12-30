"""2. Dyer's Row."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
r = Room('street', ['windows', 'lamps', 'night'], 21)
LEN, HW, H, NS, MW = 150.0, 5.0, 3.3, 9, 5.0; NM = int(LEN / MW); G1 = 3.4; GW = 1.7      # half width, storey, storeys, module, gallery
WALLS = [('plaster', c) for c in ('#e2b877', '#d99a7a', '#e8dcc0', '#b9c4a2', '#cf8f62', '#dcc9a6', '#a9b8bb', '#e6c9b0')] + [('brick', '#ffffff'), ('brick', '#e8d8c8'), ('limestone', '#f3e6d2')]
WOODS = ['#3f5a4c', '#5a2f2a', '#2f4357', '#7a5a34', '#e4ddcf', '#7a3f34', '#46606a']
def lampcol(): return R.choice(['#ffd9a0', '#ffcf8c', '#ffe3b8', '#ffc67c', '#fff0d2', '#ffd2a0', '#ffbf7a'])
def jitter(c): c = hexc(c); return tuple(max(0, min(1, x * R.uniform(.80, 1.0))) for x in c)
def tag(p, t): p['tag'] = t; return p
def rect(x0, z0, x1, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
def archw(x0, z0, x1, z1, rise): n = 10; xm, w = (x0 + x1) / 2, (x1 - x0) / 2; return [(x0, z0), (x1, z0)] + [(xm + w * cos(pi * i / n), z1 - rise + rise * sin(pi * i / n)) for i in range(n + 1)]
def glasspane(x0, z0, x1, z1, y=.16):       # uv is metres from the middle of the window's own room, which the web shader opens up into a room
    xm = (x0 + x1) / 2; return tag(r.mesh([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], 'glaze', '#ffffff', uv=[(x0 - xm, z0), (x1 - xm, z0), (x1 - xm, z1), (x0 - xm, z1)], light='win'), 'win')
def window(x0, z0, x1, z1, nx=2, nz=3, arch=0, shut=False, box=False, sill=True):
    glasspane(x0, z0, x1, z1); w, h = x1 - x0, z1 - z0; xm = (x0 + x1) / 2
    for x in (x0 + .03, x1 - .03): tag(r.box((x, .10, (z0 + z1) / 2), (.07, .09, h), 'paintmetal', '#ffffff', .008), 'wood')
    for z in (z0 + .035, z1 - .035 if not arch else z1 - arch): tag(r.box((xm, .10, z), (w, .09, .075), 'paintmetal', '#ffffff', .008), 'wood')
    for k in range(1, nx): tag(r.box((x0 + w * k / nx, .11, (z0 + z1) / 2), (.05 if nx == 2 else .032, .06, h), 'paintmetal', '#ffffff', .006), 'wood')
    for k in range(1, nz): tag(r.box((xm, .11, z0 + h * k / nz), (w, .045, .03), 'paintmetal', '#ffffff', .005), 'wood')
    if sill: r.box((xm, -.05, z0 - .04), (w + .24, .22, .08), 'limestone', '#e9dcc6', .015)
    if shut:
        for s in (-1, 1):
            with r.at(T((x0 if s < 0 else x1) + s * .02, -.02, z0), Rot(s * -.12)):
                tag(r.box((s * w * .24, -.02, h / 2), (w * .47, .035, h), 'paintmetal', '#ffffff', .006), 'shut'); [tag(r.box((s * w * .24, -.045, h * (.08 + .84 * q / 9)), (w * .38, .02, .05), 'paintmetal', '#ffffff', .004), 'shut') for q in range(10)]
    if box:
        r.box((xm, -.20, z0 + .07), (w * .9, .20, .17), 'brick', '#e0a080', .012)
        with r.to('V'):
            for k in range(22): leafy(xm + R.uniform(-.43, .43) * w, -.20 + R.uniform(-.09, .09), z0 + .15, R.uniform(.12, .30))
def leafy(x, y, z, h):
    a = R.uniform(0, 6.28); c = R.choice(['#5d7a3a', '#47662f', '#7b8c42', '#3f5a34', '#86943f']); v, f = [], []; lean = R.uniform(.05, .5); tx, ty = x + cos(a) * h * lean, y + sin(a) * h * lean
    v += [(x - .003, y, z), (x + .003, y, z), (tx, ty, z + h)]; f.append((0, 1, 2))
    for k in range(7):
        t = .25 + .11 * k; b = a + k * 2.4; L = h * R.uniform(.16, .30); w = L * .24; cx, cy, cz = x + (tx - x) * t, y + (ty - y) * t, z + h * t; dx, dy = cos(b), sin(b); n = len(v); up = R.uniform(-.1, .6) * L
        v += [(cx, cy, cz), (cx + dx * L * .45 - dy * w, cy + dy * L * .45 + dx * w, cz + up * .6), (cx + dx * L, cy + dy * L, cz + up * .7), (cx + dx * L * .45 + dy * w, cy + dy * L * .45 - dx * w, cz + up * .6)]; f.append((n, n + 1, n + 2, n + 3))
    r.mesh(v, f, 'cloth', c)
    if R.random() < .3:
        fc = R.choice(['#c8452f', '#e0b03a', '#e8e0d8', '#c86a9a'])
        for k in range(5): b = k * 1.257 + a; r.mesh([(tx, ty, z + h), (tx + .014 * cos(b - .5), ty + .014 * sin(b - .5), z + h + .006), (tx + .026 * cos(b), ty + .026 * sin(b), z + h + .003), (tx + .014 * cos(b + .5), ty + .014 * sin(b + .5), z + h + .006)], [(0, 1, 2, 3)], 'cloth', fc)
def door(x, z=0, w=.95, h=2.15, col='#ffffff', t='door'):
    tag(r.box((x, .12, z + h / 2), (w, .06, h), 'paintmetal', col, .006), t)
    for zz, hh in ((.45, .62), (1.12, .52), (1.72, .52)): [tag(r.box((x + s * w * .22, .085, z + zz), (w * .34, .02, hh), 'paintmetal', col, .012), t) for s in (-1, 1)]
    r.lathe([(0, 0)], 'brass') if 0 else r.box((x + w * .38, .06, z + 1.02), (.05, .07, .05), 'brass', bevel=.015); r.box((x, .06, z + 1.38), (.10, .02, .05), 'brass', bevel=.004)
    for s in (-1, 1): r.box((x + s * (w / 2 + .05), .06, z + h / 2 + .03), (.10, .14, h + .06), 'limestone', '#e9dcc6', .01)
    r.box((x, .06, z + h + .07), (w + .2, .14, .12), 'limestone', '#e9dcc6', .01); r.box((x, -.12, z - .02), (w + .2, .5, .07), 'limestone', '#d8ccb8', .01)
def rail(x0, x1, y, z, h=1.0, gap=.12):
    n = max(2, int((x1 - x0) / gap))
    with r.to('V'):
        r.tube([(x0, y, z + h), (x1, y, z + h)], .024, 'soot', '#ffffff', n=6); r.tube([(x0, y, z + .10), (x1, y, z + .10)], .013, 'soot', n=5)
        for k in range(n + 1): x = x0 + (x1 - x0) * k / n; r.tube([(x, y, z + .10), (x, y, z + h)], .008, 'soot', n=4, caps=False)
def balcony(x0, x1, z, d=1.0, style=0):
    r.box(((x0 + x1) / 2, -d / 2, z - .07), (x1 - x0, d, .14), 'limestone', '#e0d4c0', .015); rail(x0 + .03, x1 - .03, -d + .04, z)
    for s, x in ((1, x0 + .03), (-1, x1 - .03)):
        with r.at(T(x, 0, 0), Rot(-pi / 2)): rail(0.02, d - .04, 0, z)
    for x in (x0 + .3, x1 - .3): r.sweep([(-.05, -.04), (.05, -.04), (.05, .04), (-.05, .04)], [(x, 0, z - .75), (x, -.12, z - .42), (x, -.4, z - .22), (x, -d + .1, z - .16)], 'soot', side=lambda i: (1, 0, 0))
    if style == 1:
        for k in range(R.randint(2, 4)):
            x = R.uniform(x0 + .3, x1 - .3)
            with r.at(T(x, -d + .28, z)):
                q = R.uniform(.11, .17)
                with r.to('B', 2): r.lathe([(0, 0), (q * .75, 0), (q, q * 1.7), (q * .92, q * 1.7), (q * .85, q * 1.5), (0, q * 1.5)], 'brick', '#e8a884', n=14)
                with r.to('V'): [leafy(R.uniform(-q, q) * .7, R.uniform(-q, q) * .7, q * 1.4, R.uniform(.25, .65)) for _ in range(16)]
    if style == 2: r.tube([(x0 + .1, -d + .1, z + 1.75), (x1 - .1, -d + .1, z + 1.75)], .006, 'soot', n=4)
# ---- house-front variants, one module wide: local x across, z up, -y into the street
def wall(holes, h=H): return tag(r.plate(rect(-MW / 2, 0, MW / 2, h), holes, .32, 'plaster', '#ffffff'), 'wall')
def v_two():
    wall([rect(-1.75, .85, -.65, 2.45), rect(.65, .85, 1.75, 2.45)]); window(-1.75, .85, -.65, 2.45, shut=True); window(.65, .85, 1.75, 2.45, shut=True, box=True)
def v_balc():
    wall([rect(-1.1, .05, 1.1, 2.55)]); window(-1.1, .05, 1.1, 2.55, 4, 4, sill=False); balcony(-1.8, 1.8, 0, 1.05, 1)
def v_arch():
    wall([archw(-1.9, .8, -.6, 2.6, .5), archw(.6, .8, 1.9, 2.6, .5)]); window(-1.9, .8, -.6, 2.6, 2, 3, .5); window(.6, .8, 1.9, 2.6, 2, 3, .5, box=True)
def v_bay():
    wall([rect(-1.2, .5, 1.2, 2.6)])
    with r.at(T(0, -.62, 0)): window(-1.05, .55, 1.05, 2.55, 3, 3, sill=False); r.box((0, .2, .42), (2.4, .85, .22), 'limestone', '#e0d4c0', .02); r.box((0, .2, 2.68), (2.5, .92, .2), 'limestone', '#e0d4c0', .02)
    for s in (-1, 1):
        with r.at(T(s * 1.12, -.30, 0), Rot(s * pi / 2)): window(-.30, .55, .30, 2.55, 1, 3, sill=False)
def v_wide():
    wall([rect(-2.0, 1.0, .3, 2.4), rect(1.1, 1.3, 1.9, 2.4)]); window(-2.0, 1.0, .3, 2.4, 4, 2, box=True); window(1.1, 1.3, 1.9, 2.4, 1, 2)
def v_loggia():
    wall([archw(-2.0, .02, -.75, 2.7, .55), archw(-.62, .02, .62, 2.7, .55), archw(.75, .02, 2.0, 2.7, .55)]); [window(a, .02, b, 2.7, 2, 4, .55, sill=False) for a, b in ((-2, -.75), (-.62, .62), (.75, 2))]; balcony(-2.2, 2.2, 0, .8, 2)
def v_gal():        # the front doors off a gallery
    wall([rect(-1.95, .02, -.95, 2.2), rect(.3, .95, 1.7, 2.35)]); door(-1.45); window(.3, .95, 1.7, 2.35, 3, 2, box=R.random() < .5)
    r.lathe([(0, 0)], 'brass') if 0 else None
def v_shut():       # a shop with its shutter down
    wall([rect(-1.9, .05, 1.9, 2.55)]); tag(r.grid(lambda u, v: (-1.88 + 3.76 * u, .10 + .018 * (round(v * 60) % 2), .05 + 2.42 * v), 1, 60, 'paintmetal', '#9aa3a0', smooth=False), 'shut'); r.box((0, .06, .08), (3.76, .10, .08), 'paintmetal', '#7f8886', .01); awning(-2.0, 2.0, 2.75)
def v_shop():
    wall([rect(-2.0, .55, .55, 2.6), rect(.85, .02, 1.95, 2.6)]); window(-2.0, .55, .55, 2.6, 3, 1); window(.85, 1.0, 1.95, 2.6, 1, 1, sill=False); tag(r.box((1.4, .12, .5), (1.1, .06, 1.0), 'paintmetal', '#ffffff', .01), 'wood'); r.box((-.72, .02, .28), (2.6, .12, .5), 'walnut', bevel=.012); awning(-2.1, .7, 2.78)
def awning(x0, x1, z):
    n = 12
    for k in range(n): a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n; tag(r.mesh([(a, -.02, z), (b, -.02, z), (b, -1.15, z - .52), (a, -1.15, z - .52), (b, -1.15, z - .70), (a, -1.15, z - .70)], [(0, 1, 2, 3), (3, 2, 4, 5)], 'cloth', '#efe6d2' if k % 2 else '#ffffff', flip=True), 'awn' if not k % 2 else None)
    r.tube([(x0, -1.15, z - .52), (x1, -1.15, z - .52)], .018, 'soot', n=6); [r.tube([(x, -.02, z - .6), (x, -1.13, z - .52)], .012, 'soot', n=6) for x in (x0 + .05, x1 - .05)]
VAR = {}
def make(name, fn, n=2):
    L = []
    for _ in range(n):
        with r.record() as c, r.to('A'): fn()
        for p in c.parts:      # joinery is lit per vertex; only the masonry spends lightmap
            if p.get('tag') in ('wood', 'shut', 'door', 'awn'): p['atlas'] = 'V'
        L.append(c.parts); r.parts = [p for p in r.parts if not any(p is q for q in c.parts)] if len(c.parts) < 400 else r.parts[:-len(c.parts)]
    VAR[name] = L
for nme, fn in (('two', v_two), ('balc', v_balc), ('arch', v_arch), ('bay', v_bay), ('wide', v_wide), ('loggia', v_loggia), ('gal', v_gal), ('shut', v_shut), ('shop', v_shop)): make(nme, fn)
def put(name, m, wl, wood, dcol, awn):
    lc = lampcol()
    for p in R.choice(VAR[name]):
        q = dict(p); q['w'] = m @ p['w']; t = p.get('tag')
        if t == 'wall': q['mat'], q['tint'] = MATS[wl[0]]['id'], hexc(wl[1])
        elif t in ('wood', 'shut'): q['tint'] = hexc(wood if t == 'wood' else dcol) if name != 'shut' else p['tint']
        elif t == 'door': q['tint'] = hexc(dcol)
        elif t == 'awn': q['tint'] = hexc(awn)
        elif t == 'win': q['tint'] = jitter(lc)
        r.parts.append(q)
side = lambda s, y: T(s * HW, y, 0) @ Rot(-s * pi / 2)     # local x runs along the street, -y points into it
SPECIAL = {(1, 9): 'sixtyone', (-1, 24): 'barber', (-1, 2): 'boxes'}
for s in (-1, 1):
    i = 0
    while i < NM:
        n = min(R.choice([1, 2, 2, 3]), NM - i); wl, wood, dcol, awn = R.choice(WALLS), R.choice(['#e9e2d4', '#e9e2d4', '#c9c0ac', '#4a5a50', '#6a4a34']), R.choice(WOODS), R.choice(['#b8402f', '#3f6a5a', '#c98a35', '#2f4a6a']); top = R.choice([9, 9, 9, 8, 8])
        up = [R.choice(['two', 'balc', 'arch', 'bay', 'wide', 'loggia', 'two', 'balc']) for _ in range(3)]
        for k in range(n):
            j = i + k; y = (j + .5) * MW; m = side(s, y); sp = SPECIAL.get((s, j))
            for lv in range(top):
                nm_ = (('shut' if R.random() < .55 else 'shop') if lv == 0 else 'gal' if lv in (1, 4) else up[(lv + (lv > 4)) % 3])
                if sp == 'barber' and lv == 0: continue
                if sp == 'sixtyone' and lv == 1: continue
                if sp == 'boxes' and lv == 0: nm_ = 'shut'
                put(nm_, m @ T(0, 0, lv * H + (G1 - H if lv else 0)), wl, wood, dcol if nm_ != 'gal' else R.choice(WOODS), awn)
            if top < 9:
                with r.at(m), r.to('A'): r.box((0, .5, top * H + .6), (MW, 1.0, 1.0), wl[0], wl[1], .03)
        ya, yb = i * MW, (i + n) * MW
        with r.at(side(s, (ya + yb) / 2)), r.to('A'):
            L = yb - ya
            for lv in range(1, top + 1): z = lv * H + (G1 - H); r.box((0, -.05, z - .06), (L, .16, .16 if lv < top else .4), 'limestone', '#e9dcc6', .02)
            r.tube([(L / 2 - .1, -.10, .1), (L / 2 - .1, -.10, top * H)], .06, 'soot', n=8); [r.box((L / 2 - .1, -.05, z), (.2, .12, .05), 'soot', bevel=.005) for z in np.arange(1.5, top * H, 3.3)]
        i += n
# number sixty-one: the green door, its frame another green, the pencil marks
with r.at(side(1, 47.5) @ T(0, 0, G1)):
    with r.to('A'):
        tag(r.plate(rect(-MW / 2, 0, MW / 2, H), [rect(-1.0, .02, .0, 2.2), rect(.75, .95, 1.85, 2.35)], .32, 'plaster', '#e8dcc0'), 'x'); window(.75, .95, 1.85, 2.35, 2, 2, box=True)
    r.parts[-1]; [p.update(tint=hexc('#ffd9a0')) for p in r.parts[-400:] if p.get('tag') == 'win' and p['tint'] == (1, 1, 1)]
    with r.to('B', 4):
        r.box((-.5, .12, 1.09), (.95, .06, 2.15), 'paintmetal', '#2f6b45', .006)
        for zz, hh in ((.45, .62), (1.12, .52), (1.72, .52)): [r.box((-.5 + s * .21, .085, zz), (.32, .02, hh), 'paintmetal', '#2f6b45', .012) for s in (-1, 1)]
        for s in (-1, 1): r.box((-.5 + s * .53, .04, 1.12), (.12, .18, 2.24), 'oak' if 0 else 'paintmetal', '#4f8a3c', .01)
        r.box((-.5, .04, 2.29), (1.18, .18, .13), 'paintmetal', '#4f8a3c', .01); r.box((-.15, .05, 1.02), (.05, .08, .05), 'brass', bevel=.015); r.box((-.5, -.14, -.01), (1.2, .55, .08), 'limestone', '#d8ccb8', .01)
        with r.at(T(-.5, .070, 1.62)): r.text('61', .13, 'brass', depth=.012)
        for k in range(18): z = .86 + k * .038 + (.012 if k % 2 else 0); r.box((.03 - .03 * (k % 2), -.0515, z), (.045, .0015, .003), 'soot', '#555555', 0); r.box((.045, -.0515, z - .010), (.022, .0012, .008), 'soot', '#666666', 0) if k % 2 == 0 else None
        r.box((-.5, -.62, .012), (.75, .42, .02), 'cloth', '#7a5a3a', .006)
        r.lathe([(0, 0)], 'brass') if 0 else None
    r.light('POINT', 'lamps', (-.5, -.45, 2.65), 9, kelvin(2700), .05)
    with r.at(T(-.5, -.16, 2.62)), r.to('B', 2): r.box((0, 0, .1), (.10, .3, .03), 'brass', bevel=.006); r.lathe([(.0, -.10), (.05, -.08), (.06, -.02), (.035, .05)], 'glaze', '#ffdca0', n=12, light='bulb')
# the barber's
with r.at(side(-1, 122.5)):
    with r.to('A'): r.plate(rect(-MW / 2, 0, MW / 2, H), [rect(-2.0, .45, .75, 2.6), rect(1.0, .02, 1.95, 2.6)], .32, 'plaster', '#a9b8bb')
    with r.to('B', 2):
        r.grid(lambda u, v: (-2.0 + 2.75 * u, .10 + .018 * (round(v * 26) % 2), 1.55 + 1.05 * v), 1, 26, 'paintmetal', '#b9b09c', smooth=False); r.box((-.62, .10, 1.55), (2.75, .06, .07), 'paintmetal', '#8f8874', .01); r.box((1.475, .2, 1.3), (.95, .06, 2.56), 'paintmetal', '#7a2f2a', .01)
        for a, b, c, d_ in (((-2.2, .32, 0), (-2.2, 2.6, 0), 3.0, '#c9cdb8'),): r.mesh([(-2.3, 2.6, 0), (2.2, 2.6, 0), (2.2, 2.6, 3), (-2.3, 2.6, 3)], [(0, 1, 2, 3)], 'zellige', '#cfe0d8')
        r.mesh([(-2.3, .32, .01), (2.2, .32, .01), (2.2, 2.6, .01), (-2.3, 2.6, .01)], [(0, 1, 2, 3)], 'terrazzo'); [r.mesh([(x, .32, 0), (x, 2.6, 0), (x, 2.6, 3), (x, .32, 3)], [(0, 1, 2, 3)], 'plaster', '#d8d8c8') for x in (-2.3, 2.2)]; r.mesh([(-2.3, .32, 3), (2.2, .32, 3), (2.2, 2.6, 3), (-2.3, 2.6, 3)], [(0, 1, 2, 3)], 'plaster')
        with r.at(T(-.7, 1.35, 0), Rot(.5)):                     # the chair
            r.lathe([(0, 0), (.30, 0), (.30, .03), (.08, .07), (.06, .42), (0, .42)], 'brass', n=24); r.box((0, 0, .50), (.56, .54, .13), 'cloth', '#6e1f1c', .04, seg=3)
            with r.at(T(0, .26, .56), Rot(-.16, 'X')): r.box((0, 0, .32), (.52, .10, .62), 'cloth', '#6e1f1c', .04, seg=3); r.box((0, 0, .74), (.26, .09, .14), 'cloth', '#6e1f1c', .03, seg=3)
            for s in (-1, 1): r.box((s * .31, 0, .72), (.07, .44, .05), 'glaze', '#efeadc', .02); r.box((s * .31, 0, .61), (.03, .05, .2), 'brass', bevel=.008)
            r.box((0, -.44, .18), (.36, .20, .03), 'brass', bevel=.008); r.tube([(0, -.2, .42), (0, -.42, .2)], .02, 'brass')
        r.box((-.7, 2.5, 1.0), (1.8, .35, .05), 'travertine', '#ffffff', .01); r.box((-.7, 2.57, 1.75), (1.6, .03, 1.1), 'glaze', '#a8b8b8', .01); [r.lathe([(0, 0)], 'glaze') if 0 else None for _ in (0,)]
        for k in range(9):
            with r.at(T(-1.45 + k * .18 + R.uniform(-.03, .03), 2.48, 1.025)): q = R.uniform(.022, .035); hh = R.uniform(.10, .2); r.lathe([(0, 0), (q, 0), (q, hh * .7), (q * .4, hh * .85), (q * .4, hh), (0, hh)], 'glaze', R.choice(['#5a8a7a', '#b88a3a', '#d8d0c0', '#7a3a2a', '#3a5a7a']), n=12)
        with r.at(T(2.32 - .1, -.03, 0)): pass
        with r.at(T(1.475, .155, 1.25)): r.box((0, 0, .33), (.66, .012, .62), 'walnut', '#3a2418', .004)
        for q, (txt, sz) in enumerate((('I. VANE', .11), ('CUT  3½ MARKS', .066), ('SHAVE  2', .066))):
            with r.at(T(1.475, .146, 1.70 - q * .16)): r.text(txt, sz, 'glaze', '#f3e8cc', .004)
        with r.at(T(-2.32, -.22, 1.3)): r.lathe([(0, -.05), (.07, -.05), (.07, 0), (.05, .02), (.05, .72), (.07, .74), (.07, .8), (0, .84)], 'glaze', '#f0ece4', n=20); [r.tube([(.052 * cos(a0 + 5 * t), .052 * sin(a0 + 5 * t), .03 + .68 * t) for t in [q / 24 for q in range(25)]], .011, 'glaze', c, n=6) for a0, c in ((0, '#b8302a'), (2.09, '#2f4a7a'), (4.19, '#b8302a'))]
    r.light('AREA', 'windows', (-.2, 1.5, 2.9), 55, kelvin(3000), 1.2, aim=(-.2, 1.5, 0))
    with r.at(T(0, -.03, 2.78)), r.to('B', 2): r.box((0, 0, .12), (4.4, .06, .42), 'paintmetal', '#3a2a26', .012)
    with r.at(T(0, -.075, 2.80)), r.to('B', 2): r.text('VANE  BARBER', .24, 'brass', depth=.016, space=1.15)
# six hundred and twelve letterboxes
with r.at(side(-1, 12.5) @ T(0, -.42, 0)), r.to('B', 2.2):
    bw, bh, nx, nz = .128, .105, 36, 17; W_, H_ = bw * nx, bh * nz; r.box((0, .16, .28 + H_ / 2), (W_ + .16, .30, H_ + .16), 'walnut', bevel=.015); r.box((0, .1, .1), (W_ + .1, .4, .2), 'limestone', '#d8ccb8', .015); r.box((0, .06, .28 + H_ + .16), (W_ + .3, .5, .09), 'walnut', bevel=.02)
    for i in range(nx):
        for j in range(nz):
            x, z = (i - nx / 2 + .5) * bw, .28 + (j + .5) * bh; me = (i, j) == (20, 11)
            with r.at(T(x, 0, z)): r.box((0, 0, 0), (bw - .012, .018, bh - .012), 'brass', (1, R.uniform(.9, 1), R.uniform(.8, 1)), .004, seg=1); r.box((0, -.011, .018), (.066, .004, .014), 'soot', '#111111', 0); r.box((0, -.012, -.022), (.018, .012, .010), 'brass', bevel=.002, seg=1)
            if me:
                with r.at(T(x, -.075, z + .018), Rot(.22, 'X'), Rot(.07)): r.box((0, 0, 0), (.062, .15, .012), 'glaze', '#efe6cf', .002)
# street, kerbs, galleries
with r.to('B'):
    n = 60
    for i in range(n):
        y0, y1 = LEN * i / n, LEN * (i + 1) / n
        for s in (-1, 1): r.mesh([(0, y0, 0), (s * 3.2, y0, -.09), (s * 3.2, y1, -.09), (0, y1, 0)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], 'setts', '#ffffff')
    for s in (-1, 1):
        r.box((s * 3.30, LEN / 2, -.06), (.22, LEN, .16), 'limestone', '#cfc4b4', .02); r.box((s * 4.25, LEN / 2, -.055), (1.7, LEN, .16), 'travertine', '#d0c6b6', 0)
def gallery(s, y0, y1):
    with r.at(T(s * (HW - GW / 2), 0, 0)), r.to('B', 1.3):
        L = y1 - y0; r.box((0, (y0 + y1) / 2, G1 - .09), (GW, L, .18), 'limestone', '#ddd0bc', .015); r.box((0, (y0 + y1) / 2, G1 + .004), (GW - .1, L - .02, .012), 'travertine', '#e8dcc8', 0)
        for k in range(int(L / 5) + 1):
            y = min(y1 - .2, y0 + .2 + k * 5)
            with r.at(T(-s * (GW / 2 - .12), y, 0)): r.lathe([(.14, 0), (.14, .12), (.07, .22), (.055, .4), (.05, 2.55), (.09, 2.62), (.06, 2.7), (.13, 2.95), (.15, 3.05)], 'soot', '#cfe0d8', n=14); [r.tube([(0, q * .06, 2.62), (0, q * .3, 2.8), (0, q * .62, 3.15)], .02, 'soot', '#cfe0d8', n=6) for q in (-1, 1)]
def grail(s, y0, y1, x=None):
    with r.at(T(s * (HW - GW + .06) if x is None else x, 0, 0), Rot(pi / 2)): rail(y0, y1, 0, G1)
gallery(1, 0, LEN); gallery(-1, 0, LEN)
BRY = 62.0
grail(1, 0, 32.8); grail(1, 34.3, BRY - .75); grail(1, BRY + .75, LEN); grail(-1, 0, BRY - .75); grail(-1, BRY + .75, 71.0); grail(-1, 72.5, LEN)
def stair(s, y0, up):           # hugs the outside of the gallery
    n = 20; x = s * (HW - GW - .62)
    with r.to('B', 1.5):
        for k in range(n): y = y0 + up * (k + .5) * .33; z = G1 * (k + 1) / n; r.box((x, y, z - .04), (1.2, .37, .08), 'limestone', '#ddd0bc', .012); r.box((x, y + up * .16, z - .12), (1.16, .03, .13), 'soot', bevel=0)
        ye = y0 + up * (n * .33 + .75); r.box((x, y0 + up * (n * .33 + .75), G1 - .05), (1.2, 1.6, .10), 'limestone', '#ddd0bc', .012)
        for q in (-.6, .6): r.sweep([(-.03, -.16), (.03, -.16), (.03, .12), (-.03, .12)], [(x + q, y0, -.02), (x + q, y0 + up * n * .33, G1 - .08)], 'soot', '#cfe0d8'); 
    with r.to('V'):
        for q in ((-.6, .6) if 1 else ()):
            if q * s > 0: continue
            r.tube([(x + q, y0, 1.0), (x + q, y0 + up * n * .33, G1 + 1.0), (x + q, y0 + up * (n * .33 + 1.55), G1 + 1.0)], .024, 'soot', n=8)
            for k in range(2 * n): y = (k + .5) * .165; r.tube([(x + q, y0 + up * y, G1 * y / (n * .33)), (x + q, y0 + up * y, G1 * y / (n * .33) + 1.0)], .008, 'soot', n=4, caps=False)
            for k in range(12): y = n * .33 + .06 + k * .13; r.tube([(x + q, y0 + up * y, G1), (x + q, y0 + up * y, G1 + 1.0)], .008, 'soot', n=4, caps=False)
    with r.at(T(x, y0 + up * (n * .33 + 1.55), 0)): rail(-.6, .6, 0, G1)
stair(1, 26.6, 1); stair(-1, 78.8, -1)
# footbridges: y, storey
def bridge(y, z, w=1.4, x=None, gate=False, col='#ffffff'):
    hw = x or HW
    with r.at(T(0, y, z)), r.to('B', 1.3):
        r.box((0, 0, -.07), (2 * hw, w, .10), 'oak', '#c9a985', .01, grain='long') if 0 else [r.box((-hw + (k + .5) * 2 * hw / 40, 0, -.05), (2 * hw / 40 - .012, w, .06), 'oak', '#b89b78', .006, grain='long') for k in range(40)]
        for s in (-1, 1):
            r.sweep([(-.05, -.1), (.05, -.1), (.05, .1), (-.05, .1)], [(-hw + 2 * hw * t, s * (w / 2 + .03), -.14 - .75 * (2 * t - 1) ** 2) for t in [k / 24 for k in range(25)]], 'soot', '#cfe0d8')
            for k in range(1, 24, 2): t = k / 24; r.tube([(-hw + 2 * hw * t, s * (w / 2 + .03), -.1), (-hw + 2 * hw * t, s * (w / 2 + .03), -.14 - .75 * (2 * t - 1) ** 2)], .014, 'soot', n=5, caps=False)
            with r.at(T(0, s * (w / 2 + .03), 0)):
                n0 = len(r.parts)
                if gate: rail(-hw, 0, 0, 0); [p.update(mat=MATS['paintmetal']['id'], tint=hexc('#efe2c4')) for p in r.parts[n0:]]; n1 = len(r.parts); rail(0, hw, 0, 0); [p.update(mat=MATS['paintmetal']['id'], tint=hexc('#7a4e32')) for p in r.parts[n1:]]
                else: rail(-hw, hw, 0, 0)
bridge(BRY, G1, 1.4, HW - GW + .02, True)
with r.at(T(0, BRY, G1)), r.to('B', 3):          # the wicket, standing open, and the padlock left on it
    for s in (-1, 1): r.box((0, s * .70, .62), (.07, .07, 1.24), 'soot', bevel=.01); r.lathe([(0, 0)], 'soot') if 0 else None
    with r.at(T(.0, -.66, 0), Rot(-1.35)):
        for z in (.14, .60, 1.08): r.box((0, .62, z), (.022, 1.22, .035), 'soot', bevel=.004)
        for k in range(11): r.box((0, .06 + k * .113, .61), (.014, .014, .94), 'soot', bevel=.002, seg=1)
        r.tube([(-.02, 1.20, .62 + .0), (-.045, 1.20, .60), (-.045, 1.20, .52)], .006, 'brass', n=6); r.box((-.05, 1.20, .485), (.022, .055, .06), 'brass', bevel=.006)
for y, lv in ((22, 3), (39, 5), (88, 2), (97, 6), (113, 4), (133, 3)): bridge(y, lv * H + G1 - H)
# washing
def cloth(x0, x1, z, L, col, y=0, seed=0, shirt=False):
    n, m = max(6, int((x1 - x0) / .07)), 14; ph = seed * 1.7
    def f(u, v): d = v * L; a = .05 * v ** .7; return (x0 + (x1 - x0) * u + .012 * sin(9 * v + ph) * v, y + a * sin(u * (x1 - x0) * 11 + ph + 1.3 * v) + .03 * v * sin(3 * u + ph), z - d - .02 * sin(pi * u) * v)
    with r.to('B', 1.6): r.grid(f, n, m, 'cloth', col)
def line(y, z, items, hw=HW - .3):
    sag = lambda x: z - .35 * (1 - (x / hw) ** 2); r.atlas = 'V'; r.tube([(-hw + 2 * hw * k / 24, y, sag(-hw + 2 * hw * k / 24)) for k in range(25)], .006, 'cloth', '#d8d0c0', n=4, caps=False); r.atlas = 'A'
    for k, (x, w, L, c) in enumerate(items): cloth(x, x + w, sag(x + w / 2) - .005, L, c, y, k + y); [r.box((q, y, sag(x + w / 2)), (.012, .025, .07), 'oak', bevel=0) for q in (x + .05, x + w - .05)]
SH = ['#f2ece0', '#e8dfcf', '#c9d6da', '#e0b8a8', '#d8c48a', '#a8b89a', '#b8504a', '#f0ede6', '#6a86a0']
def random_line(y, z):
    x, it = -4.2, []
    while x < 3.6: w = R.choice([.35, .45, .6, 1.3, 1.6]); it.append((x, w, R.uniform(.5, .8) if w < 1 else R.uniform(1.1, 1.7), R.choice(SH))); x += w + R.uniform(.05, .5)
    line(y, z, it)
for y, lv in ((17, 5.5), (30, 3.6), (34, 7.4), (45, 4.6), (55, 6.6), (71, 3.7), (76, 5.7), (92, 4.5), (104, 6.5), (118, 5.4), (127, 7.4), (140, 5.6)): random_line(y, lv * H)
with r.at(T(0, 113 - .85, 0)): line(0, 3 * H + G1 + 1.55 - .55, [(-2.9, 1.7, 1.5, '#f2ece0'), (-1.05, .5, .7, '#c9d6da'), (-.42, .5, .72, '#e8dfcf'), (.3, 1.1, .55, '#7a8f6a'), (1.6, .42, .9, '#b8504a'), (2.2, .42, .9, '#b8504a')])
# strings of bulbs, wall lanterns, lamp posts
def bulbs(y0, y1, z, s=1):
    p = [(-s * (HW - .1) + 2 * s * (HW - .1) * k / 30, y0 + (y1 - y0) * k / 30, z - 1.1 * (1 - (k / 15 - 1) ** 2)) for k in range(31)]
    with r.to('V'): r.tube(p, .008, 'soot', n=4, caps=False)
    for k in range(2, 30, 2):
        with r.at(T(*p[k])): r.lathe([(0, -.15), (.035, -.13), (.045, -.09), (.03, -.04), (.018, 0)], 'glaze', '#ffd890', n=8, light='bulb')
        if k % 6 == 2: r.light('POINT', 'lamps', (p[k][0], p[k][1], p[k][2] - .1), 26, kelvin(2600), .06)
for k in range(10): bulbs(8 + k * 14.5, 14 + k * 14.5, 8.2, 1 if k % 2 else -1)
def post(x, y):
    with r.at(T(x, y, 0)), r.to('B', 1.6):
        r.lathe([(.20, 0), (.20, .10), (.12, .22), (.10, .55), (.06, .65), (.05, 2.9), (.08, 2.95), (.05, 3.05), (.04, 3.2)], 'soot', '#cfe0d8', n=18); r.tube([(-.28, 0, 2.95), (.28, 0, 2.95)], .018, 'soot', '#cfe0d8')
        with r.at(T(0, 0, 3.2)):
            for k in range(4): a = pi / 4 + k * pi / 2; r.tube([(.10 * cos(a), .10 * sin(a), 0), (.19 * cos(a), .19 * sin(a), .42)], .010, 'soot', n=5)
            r.lathe([(.11, 0), (.11, .02), (.0, .02)], 'soot', n=16); r.lathe([(.24, .42), (.20, .47), (.08, .60), (.04, .62), (.03, .70), (0, .72)], 'soot', n=16); r.lathe([(0, .05), (.07, .09), (.085, .20), (.06, .32), (.03, .38), (0, .39)], 'glaze', '#ffd9a0', n=16, light='bulb')
    r.light('POINT', 'lamps', (x, y, 3.42), 150, kelvin(2700), .09)
for y, x in ((9, 2.9), (40, -2.9), (56, 2.9), (90, 2.9), (106, -2.9), (128, 2.9)): post(x, y)
PX, PY = 1.5, 143.2; post(PX, PY)
with r.at(T(PX, PY - .07, 1.18)), r.to('B', 5):         # the switch from the kitchen
    r.box((0, -.02, 0), (.26, .03, .26), 'paintmetal', '#e8dcb8', .004); r.box((0, .02, .09), (.16, .10, .02), 'copper', bevel=.004); r.box((0, .02, -.09), (.16, .10, .02), 'copper', bevel=.004)
    with r.at(T(0, -.035, 0), Rot(pi / 2, 'X')): r.lathe([(0, .042), (.030, .040), (.048, .030), (.055, 0), (0, 0)], 'glaze', '#fbf8f0', n=32)
with r.at(T(PX, PY - .147, 1.18)), r.part('toggle'):
    with r.at(Rot(pi / 2 - .5, 'X')): r.lathe([(.009, -.01), (.009, .015), (.014, .035), (.013, .045), (0, .05)], 'brass', n=14)
r.conduit([(PX + .10, PY, 1.05), (PX + .10, PY, .24), (PX + .10, PY + .3, .03), (PX + .10, LEN - .2, .03), (3.2, LEN - .2, .03)] if 0 else [(3.38, 30, 2.95), (3.38, 131, 2.95), (3.38, PY + .6, 2.95), (3.38, PY + .6, .09), (PX + .11, PY + .6, .02), (PX + .11, PY, .05), (PX + .11, PY, 1.08), (PX + .10, PY - .03, 1.10)])
for k in range(3): r.box((PX, PY, .8 + k * 0), (.01, .01, .01), 'soot', bevel=0) if 0 else None
# ends
with r.to('A'):
    r.box((0, -.5, 16), (12, 1, 33), 'limestone', '#e6d8c2', 0)
    with r.at(T(0, .02, 0)): r.plate([(-3.1, 0), (3.1, 0)] + [(3.1 * cos(pi * k / 20), 4.4 + 3.1 * sin(pi * k / 20)) for k in range(21)], [], -.25 if 0 else .1, 'walnut')
    for x in (-1.5, 1.5): r.box((x, .16, 2.6), (2.7, .12, 5.0), 'walnut', '#d8b090', .04)
    r.plate([(-5.2, 0), (5.2, 0), (5.2, 33), (-5.2, 33)], [[(-2.4, 0), (2.4, 0)] + [(2.4 * cos(pi * k / 20), 4.2 + 2.4 * sin(pi * k / 20)) for k in range(21)]], .6, 'brick', '#f0e4d8'); p = r.parts[-1]; p['w'] = T(0, LEN, 0) @ p['w']
with r.at(T(0, LEN + .5, 0)), r.to('B'):
    r.plate([(-2.4, 0), (2.4, 0)] + [(2.4 * cos(pi * k / 20), 4.2 + 2.4 * sin(pi * k / 20)) for k in range(21)], [], .02, 'glaze', '#dfe8b8', light='way')
    for x in (-1.2, 0, 1.2): r.box((x, -.06, 3.3), (.08 if x else .16, .10, 6.6), 'paintmetal', '#e8e6dc', .01)
    for z in (1.1, 2.2, 3.3, 4.4, 5.5): r.box((0, -.06, z), (4.8, .08, .06), 'paintmetal', '#e8e6dc', .01)
    r.box((0, -.06, .4), (4.8, .12, .8), 'paintmetal', '#e8e6dc', .02)
with r.at(T(0, LEN - .06, 6.95)), r.to('B', 2): r.text('ORCHARD', .42, 'paintmetal', '#f0e8d4', .05, space=1.2)
# the sky: iron and glass, and a lamp the length of the street behind it
Z = NS * H + 1.2
with r.to('A', .6):
    for i in range(31): y = i * 5; r.sweep([(-.10, -.18), (.10, -.18), (.10, .18), (-.10, .18)], [(6.2 * cos(pi - pi * k / 16), y, Z + 2.8 * sin(pi * k / 16)) for k in range(17)], 'soot', '#cfe0d8', side=lambda i: (0, 1, 0))
    for k in range(1, 8): a = pi * k / 8; r.box((6.2 * cos(a), LEN / 2, Z + 2.8 * sin(a)), (.09, LEN, .09), 'soot', '#cfe0d8', 0)
    for s in (-1, 1): r.box((s * 6.2, LEN / 2, Z - .6), (.6, LEN, 2.6), 'limestone', '#ddd0bc', 0)
for i in range(30): r.grid(lambda u, v: (6.5 * cos(pi - pi * u), (i + v) * 5, Z + .1 + 3.05 * sin(pi * u)), 8, 1, 'glaze', ('#5b7fd0', '#6480c8', '#7a86c4')[i % 3], light='sky', flip=True)
r.glows('win', 'windows', 5.5, 4.2); r.glow['win']['room'] = 1; r.glows('bulb', 'lamps', 0, 14); r.glows('sky', 'lamps', 1.1, 1.0); r.glows('way', 'night', 1.0, 1.1)
r.light('AREA', 'night', (0, LEN / 2, Z - .5), 90, '#6f8fd8', 9, aim=(0, LEN / 2, 0), size_y=LEN)
r.light('AREA', 'night', (0, LEN + .3, 3), 170, '#f0e2a0', 4.2, aim=(0, 100, 0), size_y=5.5)
r.probe((0, 36, 3), (-5, 0, 0), (5, 150, 30)); r.probe((0, 112, 3), (-5, 0, 0), (5, 150, 30))
r.meta.update(cell=12, wet=[.55, .30], path=[[0, 4, 0, 1.8], [0, 20, 0, 2.2], [2.68, 25.2, 0, .5], [2.68, 26.4, 0, .4], [2.68, 33.2, G1, .4], [2.9, 33.7, G1, .35], [4.05, 34.6, G1, .42], [4.1, 60, G1, .42], [3.6, 62, G1, .4], [-3.6, 62, G1, .4], [-4.1, 64, G1, .42], [-4.05, 70.6, G1, .42], [-2.9, 71.8, G1, .35], [-2.68, 72.3, G1, .4], [-2.68, 79, 0, .4], [-2.4, 80.4, 0, .6], [0, 85, 0, 2.2], [0, 140, 0, 2.2], [.4, 144, 0, 1.2], [0, 149, 0, .9]])
if __name__ == '__main__': r.main(dict(
    a=dict(pos=(0, 4, 1.65), aim=(0, 60, 9), fov=82), b=dict(pos=(4.05, 41, G1 + 1.65), aim=(1, 80, 9), fov=82), c=dict(pos=(3.9, 45.6, G1 + 1.6), aim=(5, 47.1, G1 + 1.2), fov=70), d=dict(pos=(0, 58.4, G1 + 1.7), aim=(-.2, 66, G1 + .7), fov=75),
    e=dict(pos=(-.6, 119, 1.6), aim=(-5, 122.6, 1.4), fov=70), f=dict(pos=(.5, 140, 1.65), aim=(.9, 150, 2), fov=75), g=dict(pos=(-2.4, 10.8, 1.6), aim=(-5, 12.8, 1.3), fov=70), h=dict(pos=(.5, 100, 1.65), aim=(0, 40, 14), fov=85), n=dict(pos=(0, 110, 1.65), aim=(0, 150, 6), fov=80, on=['night'], exposure=3)))
