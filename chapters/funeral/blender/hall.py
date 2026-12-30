"""1. The boat hall."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
r = Room('hall', ['lamps', 'sun', 'night'])
W, LEN, SP, HT, BAY, NB = 22.0, 130.0, 14.0, 24.0, 13.0, 10     # half width, length, springing height, rise, bay
WC, WR = 24.3, 12.0                                             # the round window
STONE, WARM, DARK, BRASS = '#ffffff', '#f3e6d2', '#4a5650', '#ffffff'
def vault(a, y, d=0): return ((W - d) * cos(a), y, SP + (HT - d) * sin(a))
def arch(w, h, n=20, x=0, z=0): R_ = w / 2; return [(x - R_, z), (x + R_, z)] + [(x + R_ * cos(pi * i / n), z + h - R_ + R_ * sin(pi * i / n)) for i in range(n + 1)]
def dedupe(p): return [q for i, q in enumerate(p) if hypot(q[0] - p[i - 1][0], q[1] - p[i - 1][1]) > 1e-4]

# floor: slabs, with dark borders and a worn way up the middle
with r.to('B'):
    for i in range(NB):
        for x0, x1, m, t in ((-22, -15.5, 'travertine', '#e9e0d2'), (-15.5, -14.7, 'terrazzo', '#8b8178'), (-14.7, -5.2, 'travertine', '#fff8ec'), (-5.2, -4.6, 'terrazzo', '#8b8178'), (-4.6, 4.6, 'travertine', '#efe2cc'), (4.6, 5.2, 'terrazzo', '#8b8178'), (5.2, 14.7, 'travertine', '#fff8ec'), (14.7, 15.5, 'terrazzo', '#8b8178'), (15.5, 22, 'travertine', '#e9e0d2')):
            y1 = i * BAY + BAY + (1.6 if i == NB - 1 else 0); r.mesh([(x0, i * BAY, 0), (x1, i * BAY, 0), (x1, y1, 0), (x0, y1, 0)], [(0, 1, 2, 3)], m, t)        # under the end wall, so no light creeps in at its foot
# ribs and piers
def moulding(z, out, y0, y1, h=.9, tint=WARM):
    p = [(0, 0), (.10, 0), (.14, .10), (.30, .18), (.34, .34), (.62, .52), (.66, .66), (out, .70), (out, h), (0, h)]
    for s in (-1, 1): r.sweep([(a, b) for a, b in p], [(s * W, y0 if s < 0 else y1, z), (s * W, y1 if s < 0 else y0, z)], 'limestone', tint)
with r.record() as rib:
    n = 40; pts = [vault(pi * i / n, 0) for i in range(n + 1)]
    prof = [(-.95, -.3), (-.95, .45), (-.80, .45), (-.80, .62), (-.55, .62), (-.55, .95), (.55, .95), (.55, .62), (.80, .62), (.80, .45), (.95, .45), (.95, -.3)]
    # inward is 'up' in the profile
    P = [Vector(p) for p in pts]
    r.sweep([(a, b) for a, b in prof], pts, 'limestone', WARM, side=lambda i: (0, 1, 0), smooth=False)
    r.atlas = 'C'
    for s in (-1, 1):
        r.box((s * (W - .28), 0, SP / 2 + .2), (1.5, 1.9, SP - .4), 'limestone', STONE, .04); r.box((s * (W - .55), 0, SP / 2 + .2), (1.3, 1.1, SP - .4), 'limestone', STONE, .04)
        r.box((s * (W - .45), 0, .55), (2.1, 2.3, 1.1), 'limestone', '#cfc4b4', .06); r.box((s * (W - .5), 0, 1.2), (1.8, 2.05, .22), 'limestone', '#cfc4b4', .05)
        for k, (d, h) in enumerate(((.12, .22), (.26, .22), (.42, .3))): r.box((s * (W - .45), 0, SP - 1.0 + k * .24), (1.75 + d, 1.95 + d, h), 'limestone', WARM, .03)
r.atlas = 'A'
for i in range(1, NB + 1): r.again(rib.parts, T(0, i * BAY, 0))
# coffered vault, one bay then repeated
NA, NY = 14, 4
def coffer(a0, a1, y0, y1):
    lev = [(0, 0), (.16, 0), (.16, -.28), (.30, -.28), (.30, -.52)]; v, f = [], []; aw, yw = a1 - a0, y1 - y0; ka = 1 / (W * .97)
    for ins, d in lev: v += [vault(a0 + ins * ka, y0 + ins, d), vault(a1 - ins * ka, y0 + ins, d), vault(a1 - ins * ka, y1 - ins, d), vault(a0 + ins * ka, y1 - ins, d)]
    for k in range(len(lev) - 1):
        for j in range(4): a, b = k * 4 + j, k * 4 + (j + 1) % 4; f.append((a, b, b + 4, a + 4))
    q = (len(lev) - 1) * 4; f.append((q, q + 1, q + 2, q + 3)); return v, f
with r.record() as bay, r.to('A', .8):
    A0 = .035
    for i in range(NA):
        a0, a1 = A0 + (pi - 2 * A0) * i / NA, A0 + (pi - 2 * A0) * (i + 1) / NA
        for j in range(NY):
            y0 = .9 + (BAY - 1.8) * j / NY; y1 = .9 + (BAY - 1.8) * (j + 1) / NY; v, f = coffer(a0, a1, y0, y1); r.mesh(v, f, 'plaster', '#efe3cf', flip=False)
            am, ym = (a0 + a1) / 2, (y0 + y1) / 2; p = Vector(vault(am, ym, -.50)); nrm = -Vector((cos(am) / W, 0, sin(am) / HT)).normalized()
            with r.at(Matrix.Translation(p) @ nrm.to_track_quat('Z', 'Y').to_matrix().to_4x4()), r.to('V'): r.lathe([(.62, 0), (.60, .06), (.46, .07), (.40, .16), (.22, .17), (.14, .30), (0, .33)], 'brass', '#ffe9c0', n=12)
for i in range(1, NB): r.again(bay.parts, T(0, i * BAY, 0))
# the wall of one bay: a deep arch with a boat door in it
def side_bay(s, i):
    y = i * BAY + BAY / 2; w0 = BAY / 2 - .9; held = (s > 0 and i == 3)
    with r.at(T(s * W, y, 0), Rot(-s * pi / 2)):      # local x along the wall, local -y into the hall
        r.plate([(-w0, 0), (w0, 0), (w0, SP), (-w0, SP)], [dedupe(arch(7.6, 11))], 1.0, 'limestone', STONE)
        out, inn = dedupe(arch(8.7, 11.55)), dedupe(arch(7.6, 11.0)); r.plate(out, [inn], .22, 'limestone', WARM, .03) if 0 else None
        with r.at(T(0, -.18, 0)): r.plate([(x, z) for x, z in arch(8.8, 11.6)], [[(x, z + .0) for x, z in dedupe(arch(7.4, 10.9))]], .2, 'limestone', WARM, .025)
        with r.at(T(0, 1.0, 0)): r.plate([(-4.6, 0), (4.6, 0), (4.6, 12), (-4.6, 12)], [dedupe(arch(6.4, 10.2))], .9, 'limestone', '#e6d8c2')
        # doors
        with r.at(T(0, 1.75, 0)):
            r.plate([(-3.4, 6.7), (3.4, 6.7)] + [(3.4 * cos(pi * k / 20), 6.9 + 3.4 * sin(pi * k / 20)) for k in range(21)], [], .1, 'soot', '#ffffff')
            for sx in (-1, 1):
                r.box((sx * 1.6, .15, 3.35), (3.16, .16, 6.7), 'paintmetal', DARK, .02)
                for z, h in ((.95, 1.3), (2.75, 1.7), (4.55, 1.3), (5.95, .9)):
                    for dx in (-.76, .76): r.box((sx * 1.6 + dx, .05, z), (1.2, .1, h), 'paintmetal', DARK, .035); r.box((sx * 1.6 + dx, .0, z), (.9, .06, h - .32), 'paintmetal', '#56635c', .02)
                r.tube([(sx * .28, -.12, .9 + k * .25) for k in range(9)], .035, 'brass'); r.box((sx * 1.6, .04, .22), (3.1, .05, .4), 'brass', '#d8c8a8', .01)
            r.box((0, .05, 6.85), (6.6, .5, .34), 'limestone', WARM, .03)
            for k in range(1, 8): a = pi * k / 8; r.tube([(1.0 * cos(a), 0, 7.02 + 1.0 * sin(a)), (3.3 * cos(a), 0, 7.02 + 3.2 * sin(a))], .05, 'brass', n=6)
            for q in (1.0, 2.1): r.tube([(q * cos(pi * k / 16), 0, 7.02 + q * sin(pi * k / 16)) for k in range(17)], .05, 'brass', n=6)
            r.mesh([(-3.3, .06, 7.0), (3.3, .06, 7.0)] + [(3.3 * cos(pi * k / 16), .06, 7.0 + 3.2 * sin(pi * k / 16)) for k in range(1, 16)], [tuple(range(17))], 'glaze', '#ffb25a' if held else '#9cc4c8', light='berth' if held else 'fan')
        # berth number
        with r.at(T(0, -.55, 12.55)):
            with r.at(Rot(pi / 2, 'X')): r.lathe([(0, .05), (.62, .05), (.70, .10), (.78, .06), (.80, -.35), (0, -.35)], 'brass', n=32)
            with r.at(T(0, -.09, -.33)): r.text(str(i * 2 + (2 if s > 0 else 1)) if i * 2 + (2 if s > 0 else 1) != 8 else '4', .95, 'soot', depth=.03)
    if held: r.light('SPOT', 'lamps', (s * (W - 1.5), y, 10.5), 900, kelvin(2500), .15, aim=(s * (W - 4), y, 0), cone=1.3)
r.atlas = 'C'
for i in range(NB):
    for s in (-1, 1): side_bay(s, i)
for i in range(NB):
    for s in (-1, 1):
        y0, y1 = i * BAY + .7, i * BAY + BAY - .7; p = [(0, 0), (.10, 0), (.14, .10), (.30, .18), (.34, .34), (.62, .52), (.66, .66), (.8, .70), (.8, .9), (0, .9)]; e = [(s * W, y1, SP - .55), (s * W, y0, SP - .55)]; e = e if s > 0 else e[::-1]; r.sweep(p, e, 'limestone', WARM)
        r.box((s * (W - .08), i * BAY + 1.65, .5), (.3, 1.3, 1.0), 'limestone', '#cfc4b4', .03); r.box((s * (W - .08), i * BAY + BAY - 1.65, .5), (.3, 1.3, 1.0), 'limestone', '#cfc4b4', .03)
for s in (-1, 1): r.mesh([(s * W, 0, SP - .1), (s * W, LEN, SP - .1), (s * (W - .02), LEN, SP + 1.2), (s * (W - .02), 0, SP + 1.2)], [(0, 1, 2, 3)], 'limestone', WARM, flip=s < 0)
# end walls
def half(n=48): return [(-W - .3, 0), (W + .3, 0)] + [((W + .3) * cos(pi * k / n), SP + (HT + .3) * sin(pi * k / n)) for k in range(n + 1)]
circ = lambda R_, z, n=96: [(R_ * cos(2 * pi * k / n), z + R_ * sin(2 * pi * k / n)) for k in range(n)]
with r.at(T(0, LEN, 0)): r.plate(half(), [circ(WR + .5, WC), dedupe(arch(5.0, 7.4))], 2.2, 'limestone', STONE)
for q in (-1, 1): r.box((q * (3.22 + 21.9) / 2, LEN - .056, .15), (21.9 - 3.22, .10, .42), 'limestone', WARM, .02)
for q in (-1, 1): r.box((q * (3.22 + 21.9) / 2, LEN - .51, .012), (21.9 - 3.22, .80, .05), 'terrazzo', '#8b8178', .006)   # both stop short of the wall: the window's lamps stand inside its thickness
for q in (-1, 1): r.box((q * (3.3 + 22.2) / 2, LEN + 1.06, .7), (22.2 - 3.3, 2.08, 1.8), 'limestone', STONE, 0)   # solid foot: the baker samples a little past an edge, and the hollow wall is lit inside
with r.at(T(0, 0, 0), Rot(pi)): r.plate(half(), [dedupe(arch(9, 13))], 2.0, 'limestone', STONE)
with r.at(T(0, LEN - .25, WC), Rot(pi / 2, 'X')):
    r.lathe([(WR + 1.7, 0), (WR + 1.6, .22), (WR + 1.2, .26), (WR + 1.05, .45), (WR + .55, .5), (WR + .4, .30), (WR + .0, .28), (WR - .05, -1.2)], 'limestone', WARM, n=128)
r.atlas = 'A'
# window bars: the same rule is written in the web shader for the light shafts
with r.at(T(0, LEN + .6, WC)):
    for q, t in ((WR * .3385, .17), (WR * .677, .17), (WR, .2)): r.tube([(q * cos(2 * pi * k / 96), 0, q * sin(2 * pi * k / 96)) for k in range(96)], t, 'paintmetal', '#3a4440', closed=True, n=8)
    for n, a, b, t in ((8, 0, WR * .3385, .13), (16, WR * .3385, WR * .677, .11), (32, WR * .677, WR, .09)):
        for k in range(n): c = 2 * pi * (k + .5) / n; r.tube([(a * cos(c), 0, a * sin(c)), (b * cos(c), 0, b * sin(c))], t, 'paintmetal', '#3a4440', n=6, caps=False)
    with r.at(Rot(pi / 2, 'X')): r.lathe([(0, .35), (.4, .3), (.55, .1), (.55, -.2)], 'brass', n=24)
# way out under the window
with r.at(T(0, LEN, 0)): r.plate(arch(6.2, 8.0), [dedupe(arch(4.9, 7.35))], .01, 'limestone', WARM); r.plate([(x, z) for x, z in arch(6.2, 8.0)], [dedupe(arch(4.9, 7.35))], -.3 if 0 else .02, 'limestone', WARM)
with r.at(T(0, LEN - .2, 0)): r.plate(arch(6.4, 8.1), [dedupe(arch(5.0, 7.4))], .22, 'limestone', WARM, .03)

# the way in: shut boat doors
with r.at(T(0, -1.2, 0)):
    for s in (-1, 1): r.box((s * 2.28, 0, 6.5), (4.5, .3, 13), 'paintmetal', DARK, .03); [r.box((s * 2.28, .2, 1.4 + k * 2.4), (3.8, .16, 2.0), 'paintmetal', '#56635c', .05) for k in range(5)]
r.box((0, -.6, -.05), (9, 1.4, .1), 'terrazzo', '#8b8178', 0)

# pendant lamps
def globe(x, y, z, top):
    with r.at(T(x, y, z)):
        r.lathe([(0, -.62)] + [(.62 * sin(a), -.62 * cos(a)) for a in [pi * k / 16 for k in range(1, 15)]] + [(.2, .58)], 'glaze', '#ffecd0', n=32, light='globe')
        with r.to('V'): r.lathe([(.20, .54), (.34, .60), (.34, .68), (.12, .74), (.09, 1.0), (.16, 1.06), (.05, 1.15), (.05, 1.3)], 'brass', n=20); r.tube([(.62 * cos(2 * pi * k / 32), .62 * sin(2 * pi * k / 32), 0) for k in range(32)], .03, 'brass', closed=True, n=6); r.tube([(0, 0, 1.25), (0, 0, top - z)], .03, 'brass', n=6, caps=False)
    r.light('POINT', 'lamps', (x, y, z), 620, kelvin(3500), .6)
for i in range(NB):
    for s in (-1, 1): globe(s * 10, i * BAY + BAY / 2, 9.2, SP + HT * sqrt(1 - (10 / W) ** 2) + .2)
r.glows('globe', 'lamps', 0.0, 9); r.glows('fan', 'lamps', .35, .35); r.glows('berth', 'lamps', 4, 4)

# benches, back to back
with r.record() as bench, r.to('B', 1.6):
    for s in (-1, 1):
        for k in range(5): r.box((0, s * (.14 + k * .095), .45 + .012 * abs(k - 2)), (3.6, .085, .035), 'oak', '#e8cfa8', .008, grain='long')
        for k in range(6): r.box((0, s * (.085 - .012 * k + .03), .58 + k * .105), (3.6, .03, .085), 'oak', '#e8cfa8', .008, grain='long')
        for x in (-1.72, -.58, .58, 1.72):
            r.box((x, s * .30, .40), (.05, .56, .06), 'soot', bevel=.01); r.box((x, s * .52, .2), (.05, .06, .40), 'soot', bevel=.01); r.box((x, s * .53, .015), (.09, .14, .03), 'soot', bevel=.01)
            r.tube([(x, s * .08, .66), (x, s * .30, .68), (x, s * .50, .67), (x, s * .56, .60), (x, s * .54, .44)], .02, 'brass', n=8)
    for x in (-1.72, -.58, .58, 1.72): r.box((x, 0, .6), (.05, .10, 1.2), 'soot', bevel=.01)
    r.box((0, 0, 1.215), (3.7, .16, .05), 'oak', '#d9ba8c', .015, grain='long')
for p in bench.parts: p['w'] = T(-9, 20, 0) @ p['w']
spots = [(x, y) for y in range(20, 122, 7) for x in (-11.4, -7.3, 7.3, 11.4) if (x, y) != (-9, 20)]
base = [dict(p, w=T(9, -20, 0) @ p['w']) for p in bench.parts]
for x, y in spots:
    if abs(y - 69) > 200: continue
    r.parts += [dict(p, w=T(x, y, 0) @ Rot(R.uniform(-.015, .015)) @ p['w']) for p in base]
r.parts = [p for p in r.parts if not any(p is q for q in bench.parts)]

# luggage
LC = ['#5c2f22', '#2f3b34', '#7a5a34', '#3a3230', '#6b2a2a', '#26323f', '#8d7a55']
def case(x, y, w, h, d, rot, tint, stand=False, z=0):
    with r.at(T(x, y, z), Rot(rot)), r.to('B', 2):
        r.box((0, 0, h / 2), (w, d, h), 'cloth', tint, .025, seg=3); r.box((0, 0, h * .5), (w + .006, d + .006, .012), 'soot', bevel=0)
        for s in (-1, 1): r.box((s * w * .30, 0, h / 2), (.035, d + .014, h + .014), 'walnut', '#c08a5a', .004)
        for a in (-1, 1):
            for b in (-1, 1):
                for c in (0, 1): r.box((a * (w / 2 - .025), b * (d / 2 - .025), c * (h - .05) + .025), (.065, .065, .065), 'brass', bevel=.012)
        r.tube([(-.09, 0, h), (-.08, 0, h + .045), (.08, 0, h + .045), (.09, 0, h)], .011, 'walnut', n=8)
for x, y, rot in ((-5.9, 33.4, .3), (6.0, 47, -.4), (5.7, 48, 1.3), (-13.3, 54.6, .2), (9.6, 63, .1), (-6.1, 75.5, -.2), (13.2, 82, 1.7), (-5.8, 83, .5)): case(x, y, R.uniform(.5, .85), R.uniform(.38, .6), R.uniform(.2, .3), rot, R.choice(LC))
# Leonie Marchetti's trunk, on end
with r.at(T(5.35, 27.2, 0), Rot(.35)), r.to('B', 3):
    r.box((0, 0, .62), (.72, .62, 1.2), 'cloth', '#3d4a3c', .02, seg=3); r.box((0, -.02, .62), (.735, .02, 1.215), 'brass', bevel=.004)
    for z in (.06, .33, .9, 1.18): r.box((0, 0, z), (.745, .645, .05), 'oak', '#c79a63', .008)
    for a in (-1, 1):
        for b in (-1, 1):
            for z in (.05, 1.19): r.box((a * .34, b * .29, z), (.10, .10, .10), 'brass', bevel=.02)
    r.box((0, -.33, .74), (.14, .04, .16), 'brass', bevel=.01)
    for k, (x, z, t, a) in enumerate(((-.19, .52, '#c9b37c', .1), (.16, .46, '#8fb0a8', -.14), (.2, .62, '#c56a4a', .2), (-.12, .74, '#d8d2c2', -.06), (-.22, 1.03, '#d6a23f', .12))):
        with r.at(T(x, -.314, z), Rot(a, 'Y')): r.box((0, 0, 0), (.17, .004, .11), 'glaze', t, 0); r.box((0, -.003, .02), (.12, .002, .012), 'soot', bevel=0); r.box((0, -.003, -.02), (.09, .002, .010), 'soot', bevel=0)
# departures board, hung across the hall
BY, BZ = 40.0, 6.4
with r.at(T(0, BY, BZ)), r.to('B', 1.5):
    r.box((0, 0, 2.3), (15.4, .7, 5.2), 'paintmetal', '#23292a', .05); r.box((0, 0, 4.98), (15.8, .95, .24), 'brass', bevel=.03); r.box((0, 0, -.36), (15.8, .95, .18), 'brass', bevel=.03)
    for s in (-1, 1): r.tube([(s * 6.2, 0, 5), (s * 6.2, 0, SP + HT * sqrt(1 - (6.2 / W) ** 2) - BZ + .2)], .06, 'brass', n=8, caps=False)
    with r.at(T(0, -.40, 4.12)): r.text('ARRIVALS', .52, 'glaze', '#f1e4c4', .03, space=1.25)
    rows = ['', 'HOLLIS    BOAT 1    ARRIVED 09:40'] + [''] * 8; cols = 34; cw, ch = .425, .345
    for j, line in enumerate(rows):
        z = 3.55 - j * .385
        for i in range(cols):
            x = (i - cols / 2 + .5) * cw; r.box((x, -.365, z), (cw - .05, .05, ch), 'soot', '#3a3f42', .006, seg=1)
            if i < len(line) and line[i] != ' ':
                with r.at(T(x, -.41, z - .115)): r.text(line[i], .31, 'glaze', '#ffdf9a', .012, light='flap')
            r.box((x, -.392, z), (cw - .05, .012, .008), 'soot', '#000000', 0)
r.glows('flap', 'lamps', 1.6, 1.6)
# the kiosk: a round counter with a clock on it
KY = 96
with r.at(T(0, KY, 0)), r.to('B', 1.8):
    gap = .42; a0, a1 = pi / 2 + gap, pi / 2 - gap + 2 * pi     # opening faces the way out
    r.lathe([(3.0, 0), (3.0, .16), (2.92, .2), (2.92, 1.0), (3.02, 1.04)], 'walnut', '#ffffff', n=64, a0=a0, a1=a1); r.lathe([(3.02, 1.04), (3.14, 1.06), (3.16, 1.10), (3.12, 1.14), (2.42, 1.14), (2.40, 1.06), (2.5, 1.04)], 'travertine', '#8f9a8c', n=64, a0=a0, a1=a1); r.lathe([(2.5, 1.04), (2.5, 0)], 'walnut', '#ffffff', n=64, a0=a0, a1=a1)
    for s in (0, 1):
        a = a0 if s == 0 else a1; r.mesh([(q * cos(a), q * sin(a), z) for q, z in ((2.5, 0), (2.95, 0), (2.95, 1.06), (2.5, 1.06))], [(0, 1, 2, 3) if s else (3, 2, 1, 0)], 'walnut')
    m = 18
    for k in range(m): a = a0 + (a1 - a0) * (k + .5) / m; [r.box((2.94 * cos(a), 2.94 * sin(a), .6), (.05, .62 - q, .62 - q), 'walnut', c, .012, rot=a) for q, c in ((0, '#d8b090'), (.16, '#ffffff'))]
    cn = 10
    for k in range(cn + 1):
        a = a0 + (a1 - a0) * k / cn; r.tube([(2.76 * cos(a), 2.76 * sin(a), 1.14), (2.76 * cos(a), 2.76 * sin(a), 2.95)], .035, 'brass', n=10, caps=False)
    for z in (1.42, 2.5): r.tube([(2.76 * cos(a0 + (a1 - a0) * k / 64), 2.76 * sin(a0 + (a1 - a0) * k / 64), z) for k in range(65)], .016, 'brass', n=6)
    with r.to('V'):
        for k in range(150): a = a0 + (a1 - a0) * (k + .5) / 150; r.tube([(2.76 * cos(a), 2.76 * sin(a), 1.42), (2.76 * cos(a), 2.76 * sin(a), 2.5)], .008, 'brass', n=5, caps=False)
    r.lathe([(2.3, 2.95), (3.05, 2.95), (3.12, 3.0), (3.12, 3.08), (3.25, 3.16), (3.25, 3.3), (2.4, 3.55), (1.1, 3.85), (.75, 4.0), (.75, 4.4), (.6, 4.45), (0, 4.45)], 'walnut', '#ffffff', n=64); r.lathe([(3.0, 2.955), (0, 2.955)][::-1], 'plaster', '#efe3cf', n=48)
    r.tube([(3.26 * cos(2 * pi * k / 96), 3.26 * sin(2 * pi * k / 96), 3.23) for k in range(96)], .035, 'brass', closed=True, n=8)
    r.box((0, 0, 5.05), (1.25, 1.25, 1.25), 'brass', bevel=.12, seg=4); r.lathe([(.5, 5.66), (.42, 5.8), (.16, 5.95), (.10, 6.15), (.17, 6.28), (.1, 6.42), (0, 6.5)], 'brass', n=24)
    for k in range(4):
        with r.at(Rot(k * pi / 2), T(0, -.64, 5.05)):
            r.mesh([(.5 * cos(2 * pi * q / 40), -.005, .5 * sin(2 * pi * q / 40)) for q in range(40)], [tuple(range(40))], 'glaze', '#fff0cf', light='clock'); r.tube([(.52 * cos(2 * pi * q / 40), -.01, .52 * sin(2 * pi * q / 40)) for q in range(40)], .03, 'brass', closed=True, n=8)
            for q in range(12):
                with r.at(Rot(q * pi / 6, 'Y')): r.box((0, -.02, .42), (.022 if q % 3 else .045, .012, .09), 'soot', bevel=0)
            for ang, l_, w_ in ((radians(302), .27, .035), (radians(60), .40, .022)):
                with r.at(Rot(ang, 'Y')): r.box((0, -.03, l_ / 2 - .04), (w_, .012, l_), 'soot', bevel=0)
    for k in range(6): a = 2 * pi * k / 6; r.light('POINT', 'lamps', (1.7 * cos(a), 1.7 * sin(a), 2.75), 16, kelvin(2600), .06)
    # inside: stool, ledgers, and the lever by the opening
    r.box((0, -1.9, .72), (1.9, .55, .05), 'oak', '#d9ba8c', .01, grain='long'); [r.box((x, -1.9, .36), (.06, .5, .70), 'oak', '#d9ba8c', .01) for x in (-.88, .88)]
    for k in range(9): r.box((-.7 + k * .085, -1.95, .745 + .14), (R.uniform(.035, .07), .22, R.uniform(.24, .31)), 'cloth', R.choice(LC), .004)
    r.lathe([(.18, .60), (.19, .64), (.17, .68), (0, .69)], 'walnut', '#d8a070', n=24); [r.tube([(.1 * cos(a), .1 * sin(a), .6), (.2 * cos(a), .2 * sin(a), 0)], .014, 'soot') for a in (0, 1.57, 3.14, 4.71)]
r.glows('clock', 'lamps', 2.5, 2.2)
# left luggage
with r.at(T(-7.6, 24, 0), Rot(pi / 2 + .06)), r.to('B', 3):          # local -y faces the middle of the hall
    r.box((0, 0, .47), (3.6, .72, .94), 'walnut', '#ffffff', .015); r.box((0, 0, .965), (3.76, .86, .05), 'oak', '#d9b27e', .012, grain='long')
    for k in range(5): r.box((-1.42 + k * .71, -.37, .47), (.62, .03, .78), 'walnut', '#d8b090', .012); r.box((-1.42 + k * .71, -.385, .47), (.44, .03, .60), 'walnut', '#ffffff', .012)
    for x in (-1.75, 1.75): r.box((x, .30, 1.6), (.06, .06, 1.25), 'brass', bevel=.006)
    r.box((0, .30, 2.32), (3.7, .07, .42), 'walnut', bevel=.018)
    with r.at(T(0, .258, 2.23)): r.text('LEFT LUGGAGE', .21, 'brass', depth=.014, space=1.12)
    with r.at(T(0, 1.75, 0)):                                       # wire racks
        for x in (-1.8, -.6, .6, 1.8):
            for y in (-.32, .32): r.tube([(x, y, 0), (x, y, 2.3)], .018, 'soot', n=8)
        for z in (.18, .95, 1.72):
            for y in (-.32, .32): r.tube([(-1.8, y, z), (1.8, y, z)], .011, 'soot', n=6)
            with r.to('V'): [r.tube([(-1.8 + .06 * k, -.32, z), (-1.8 + .06 * k, .32, z)], .0045, 'paintmetal', n=5, caps=False) for k in range(61)]
    def tag(x, y, z, rot=0):
        with r.at(T(x, y, z), Rot(rot), Rot(.12, 'Y')): r.box((0, 0, 0), (.055, .003, .095), 'glaze', '#d9c08a', 0); r.tube([(0, 0, .045), (.01, .01, .10), (.0, .02, .16)], .0016, 'cloth', '#b89a6a', n=5)
    with r.at(T(1.18, 1.75, .19)):                                    # tin trunk
        r.box((0, 0, .22), (.88, .50, .42), 'paintmetal', '#54706c', .02, seg=3); r.box((0, 0, .30), (.892, .512, .018), 'paintmetal', '#3a504d', .003); r.box((0, -.26, .27), (.09, .02, .11), 'brass', bevel=.006); [r.box((s * .30, 0, .22), (.05, .515, .432), 'paintmetal', '#48625f', .006) for s in (-1, 1)]; tag(.10, -.275, .16)
    with r.at(T(0, 1.75, .96)):                                       # birdcage under a cloth
        r.lathe([(.235, 0), (.24, .03), (.225, .05)], 'brass', n=32)
        def drape(u, v): a = 2 * pi * u; q = (1 - v); rr = .23 * min(1, 1.9 * sqrt(max(0, 1 - v))) if v > .72 else .23 + .02 * (1 - v / .72); f = 1 + .06 * sin(a * 9 + 2 * sin(a * 2)) * (1 - v) ** .7; return (rr * f * cos(a), rr * f * sin(a), .035 + .50 * v)
        r.grid(drape, 72, 22, 'cloth', '#7c3f39', closed_u=True, solid=True); r.tube([(.035 * cos(q), 0, .565 + .035 * sin(q)) for q in [2 * pi * k / 16 for k in range(16)]], .005, 'brass', closed=True, n=6); tag(.16, -.20, .30)
    with r.at(T(-.95, 1.42, 0), Rot(-.10, 'X')):                      # the cello, standing against the rack
        pr = [(0, .02), (.215, .06), (.245, .20), (.235, .36), (.175, .50), (.16, .60), (.19, .72), (.185, .84), (.10, .95), (.062, 1.02), (.055, 1.20), (.075, 1.27), (.07, 1.33), (0, 1.36)]
        out = pr + [(-x, z) for x, z in pr[1:-1]][::-1]; sm = []
        for i in range(len(out)):
            p0, p1, p2, p3 = (out[(i + j - 1) % len(out)] for j in range(4)); sm += [tuple(.5 * (2 * p1[c] + (p2[c] - p0[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t * t + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * t ** 3) for c in (0, 1)) for t in (0, .25, .5, .75)]
        r.plate(sm, [], .26, 'cloth', '#25211f', .035); r.box((.0, -.01, .55), (.03, .02, .06), 'brass', bevel=.004); [r.box((s * .2, -.005, z), (.03, .025, .05), 'brass', bevel=.004) for s in (-1, 1) for z in (.25, .75)]; r.tube([(.17, -.02, .52), (.20, -.07, .54), (.20, -.07, .66), (.17, -.02, .68)], .011, 'walnut', n=8); tag(.02, -.05, .9)
    for y in (0.35, 2.0): r.light('POINT', 'lamps', (0, y, 2.6), 14, kelvin(3000), .05)
    r.tube([(-1.2, 1.1, 2.75), (1.2, 1.1, 2.75)], .02, 'brass', n=8)
# bench 14, a little out of line with the rest
with r.at(T(5.75, 52.6, 0), Rot(-.10)):
    r.parts += [dict(p, w=r.stack[-1] @ p['w']) for p in base]
    with r.to('B', 4), r.at(T(-1.72, -.33, .695)): r.box((0, 0, 0), (.05, .52, .035), 'oak', '#d9ba8c', .01, grain='long')
    with r.to('B', 4), r.at(T(-.9, -.115, 1.09)): r.box((0, 0, 0), (.12, .008, .07), 'brass', bevel=.003)
    with r.to('B', 4), r.at(T(-.9, -.120, 1.068)): r.text('14', .055, 'soot', depth=.003)
# bench under the board, where the lamp is waiting
with r.at(T(1.9, 38.2, 0), Rot(.0)): r.parts += [dict(p, w=r.stack[-1] @ p['w']) for p in base]
# the name over the gate
nm = 'NO TROUBLE AT ALL'
with r.at(T(0, LEN - .40, 8.92)), r.to('B', 1.5):
    o = r.text(nm[:-1], 1.12, 'brass', '#c9a377', .16, align='LEFT', space=1.12); bpy.context.view_layer.update(); w_ = max(v.co.x for v in o['o'].data.vertices)
    q = r.text('L', 1.12, 'glaze', '#dcd8ce', .16, align='LEFT'); tw = w_ + .12 + .62; o['w'] = o['w'] @ T(-tw / 2, 0, 0); q['w'] = q['w'] @ T(-tw / 2 + w_ + .12, 0, 0)
# the gate: rails, a turnstile, a tally box with a lever, and this spring's copper
GY = 121.0; GX = 1.25
with r.to('B', 2):
    for s in (-1, 1):
        for k in range(14): x = s * (2.35 + k * .55); r.lathe([(.06, 0), (.06, .04), (.028, .08), (.028, 1.0), (.045, 1.02), (.0, 1.08)], 'brass', n=12) if 0 else None
        for x0, x1 in ((2.0, 9.6),):
            for z in (.28, .62, 1.04): r.tube([(s * x0, GY, z), (s * x1, GY, z)], .028 if z > 1 else .016, 'brass', n=10)
            for k in range(8): x = s * (x0 + (x1 - x0) * k / 7); 
            for k in range(8):
                with r.at(T(s * (x0 + (x1 - x0) * k / 7), GY, 0)): r.lathe([(.085, 0), (.085, .03), (.035, .06), (.032, 1.02), (.05, 1.06), (.03, 1.12), (0, 1.13)], 'brass', n=16)
    with r.at(T(GX + .45, GY, 0)):                                  # tally box
        r.box((0, 0, .52), (.34, .62, 1.04), 'paintmetal', '#2f4640', .03, seg=3); r.box((0, 0, .06), (.40, .68, .12), 'brass', bevel=.012); r.box((0, 0, 1.06), (.38, .66, .05), 'brass', bevel=.015)
        r.box((0, -.315, .80), (.27, .02, .12), 'brass', bevel=.006); [r.box((-.105 + k * .035, -.328, .80), (.031, .01, .07), 'soot', '#111111', .003) for k in range(7)]
        for k, ch in enumerate('0000001'):
            with r.at(T(-.105 + k * .035, -.336, .78)): r.text(ch, .05, 'glaze', '#f4ecd8', .002, light='tally')
        r.box((.19, 0, .86), (.05, .16, .22), 'brass', bevel=.01)
    r.box((-GX - .30, GY, .52), (.12, .55, 1.04), 'brass', bevel=.02)
    r.box((0, GY + 3.2, .06), (9, 6.6, .12), 'limestone', '#cfc4b4', .02)     # the step, a thumb too high
with r.part('arms', (GX + .22, GY, .78)):
    with r.at(T(GX + .22, GY, .78)):
        for k in range(3):
            with r.at(Rot(2 * pi * k / 3 + pi, 'X')): r.tube([(-.02, 0, 0), (-.10, 0, .10), (-1.25, 0, .10)] if 0 else [(-.05, 0, .04), (-.30, 0, .42)], .022, 'brass', n=12)
        with r.at(Rot(-pi / 2, 'Y')): r.lathe([(.09, -.02), (.09, .05), (.05, .09), (0, .10)], 'brass', n=24)
with r.part('lever', (GX + .70, GY, .86)):
    with r.at(T(GX + .70, GY, .86)):
        with r.at(Rot(pi / 2, 'Y')): r.lathe([(.055, -.03), (.055, .03), (.03, .045), (0, .045)], 'brass', n=24)
        r.tube([(0, 0, 0), (.015, 0, .16), (.015, 0, .30)], lambda q: .016 - .004 * q, 'brass', n=12)
        with r.at(T(.015, 0, .30)): r.lathe([(0, 0), (.02, .005), (.026, .05), (.024, .12), (.012, .145), (0, .148)], 'walnut', '#d8a070', n=20)
r.glows('tally', 'lamps', 1.2, 1.4)
r.conduit([(W - 1.55, 30, 1.32), (W - 1.55, 126.2, 1.32), (W - 1.55, 128.9, 1.32), (9.9, 129.93, 1.32), (9.9, 129.93, .16), (9.9, GY + .35, .16), (GX + .60, GY + .35, .16), (GX + .60, GY + .35, .55), (GX + .60, GY + .28, .55)])
with r.to('B', 3): r.box((W - 1.58, 30, 1.32), (.10, .26, .34), 'copper', '#ffe9dd', .012)
# shutters that slide over the window
for s, n in ((-1, 'shl'), (1, 'shr')):
    with r.part(n, (0, LEN + 1.5, WC)):
        with r.at(T(0, LEN + 1.5, WC)): r.plate([(s * abs(x), z) for x, z in [((WR + 1.2) * sin(pi * k / 48), (WR + 1.2) * cos(pi * k / 48)) for k in range(49)]], [], .2, 'paintmetal', '#2a3230'); [r.box((s * (1 + k * 1.6), -.06, 0), (.16, .12, 2 * sqrt(max(.1, (WR + 1) ** 2 - (1 + k * 1.6) ** 2))), 'paintmetal', '#38423f', .02) for k in range(8)]
# light
sd = Vector((.16, -cos(radians(27)), -sin(radians(27)))).normalized()
o = r.light('SUN', 'sun', (0, 200, 60), 26, kelvin(5200), aim=tuple(Vector((0, 200, 60)) + sd), angle=.012)
r.light('AREA', 'sun', (0, LEN + 1.9, WC), 5200, '#8fb4ff', 24, aim=(0, 60, 8), size_y=24)
r.box((0, LEN + 3, 30), (.01, .01, .01), 'soot', bevel=0)
with r.at(T(0, LEN + 2.2, 0)): r.plate(arch(5.0, 7.4), [], .05, 'glaze', '#ffcf96', light='way')      # the street, seen as light through frosted doors
with r.at(T(0, LEN + 2.1, 0)):
    for x in (-1.65, -.82, 0, .82, 1.65): r.box((x, 0, 3.7), (.10 if x else .18, .14, 7.4), 'walnut', bevel=.012)
    for z in (.5, 2.2, 3.9, 5.0): r.box((0, 0, z), (5, .12, .12 if z != .5 else 1.0), 'walnut', bevel=.012)
r.glows('way', 'night', .25, .5); r.light('AREA', 'night', (0, LEN + 1.95, 3.2), 260, kelvin(3000), 4.4, aim=(0, 100, 0), size_y=6)
for i in range(NB):
    for s in (-1, 1): r.light('AREA', 'night', (s * (W + 1.6), i * BAY + BAY / 2, 8.4), 26, '#7fa8c8', 5.5, aim=(0, i * BAY + BAY / 2, 4), size_y=2.4)
r.probe((0, 40, 4), (-22, 0, 0), (22, 130, 36)); r.probe((0, 84, 3), (-22, 0, 0), (22, 130, 36))
r.meta.update(sun=list(sd), window=dict(c=[0, LEN + .6, WC], r=WR), path=[[0, 5, 0, 4], [-.5, 24, 0, 4.2], [-1.2, 36, 0, 3.2], [0, 48, 0, 4.2], [0, 86, 0, 4.2], [4.7, 96, 0, 1.0], [2.0, 104, 0, 3], [0, 116, 0, 2.4], [0, 120, 0, .7], [0, 123.5, .12, .8], [0, 128.6, .12, 1.6]])
r.main(dict(
    a=dict(pos=(0, 6, 1.65), aim=(0, 60, 9), fov=80), b=dict(pos=(-6, 58, 1.65), aim=(8, 128, 11), fov=80), c=dict(pos=(.6, 111, 1.65), aim=(0, 130, 6), fov=85), d=dict(pos=(-1.5, 20.5, 1.65), aim=(-9, 24.4, 1.2), fov=70), e=dict(pos=(0, 118, 1.65), aim=(0, 30, 13), fov=85),
    k=dict(pos=(2, 60, 1.65), aim=(-20, 72, 13), fov=40), l=dict(pos=(-3, 122, 1.3), aim=(-7, 131, .6), fov=60),
    f=dict(pos=(.3, 119.2, 1.55), aim=(1.7, 121, .85), fov=60), g=dict(pos=(-.5, 30, 1.65), aim=(1, 40, 5), fov=85), n=dict(pos=(0, 104, 1.65), aim=(0, 130, 6), fov=80, on=['night'], exposure=3), i=dict(pos=(4.4, 50.6, 1.5), aim=(5.2, 52.5, .9), fov=55))
)
