"""The winter garden: under a hill, under glass, under a sun somebody made."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *; from plants import *
import layout as Lo
r = Room('garden', ['day', 'glow'], 21); CX, HW, SP, HT, D = -64.0, 20.0, 9.0, 14.0, 24.0; q = random.Random(3); IRON = '#e8efe4'
roof = lambda t, d=0: (CX - (HW - d) * cos(pi * t), SP + (HT - d) * sin(pi * t)); bump = lambda x, y: .16 * sin(x * .5 + 1) * sin(y * .4) + .10 * sin(x * .23 + y * .31)
path = lambda x: 5.2 + 1.5 * sin((x - CX) * .16)                       # the walk goes across, in front of the bench
def lawn(x, y): return .06 + max(0, bump(x, y)) * min(1, abs(y - path(x)) / 3)
with r.to('A'):
    r.grid(lambda u, v: (CX - HW + 2 * HW * u, D * v, lawn(CX - HW + 2 * HW * u, D * v)), 70, 40, 'litter', '#a8d060')
    r.grid(lambda u, v: ((x := CX - HW + 2 * HW * u), path(x) - 1.3 + 2.6 * v, .13), 60, 2, 'setts', '#ffeccc')
    r.plate([(CX - HW, 0), (CX + HW, 0)] + [(CX + HW * cos(pi * k / 40), SP + HT * sin(pi * k / 40)) for k in range(41)], [[(CX + x, z + 1.0) for x, z in [(-6, 0), (6, 0)] + [(6 * cos(pi * k / 16), 9 + 6 * sin(pi * k / 16)) for k in range(17)]]], .6, 'ashlar', '#e8dcc4') if 0 else None
    for y in (D,): r.box((CX, y + .3, 1.2), (2 * HW, .6, 2.4), 'brick', '#ffd8c0', .03); r.box((CX, y + .2, 2.45), (2 * HW, .9, .16), 'ashlar', '#e8dcc4', .03)
    for s in (-1, 1): r.box((CX + s * (HW - .2), D / 2, 1.2), (.5, D, 2.4), 'brick', '#ffd8c0', .03); r.box((CX + s * (HW - .2), D / 2, 2.45), (.8, D, .16), 'ashlar', '#e8dcc4', .03)
with r.to('V'):       # iron
    for i in range(9):
        y = i * D / 8; big = i % 2 == 0; r.sweep([(-.05 - .05 * big, -.16 - .12 * big), (.05 + .05 * big, -.16 - .12 * big), (.05 + .05 * big, .1), (-.05 - .05 * big, .1)], [(CX - HW + .1, y, 2.4)] + [(roof(k / 40, .1)[0], y, roof(k / 40, .1)[1]) for k in range(41)] + [(CX + HW - .1, y, 2.4)], 'paintmetal', IRON, side=lambda i: (0, 1, 0))
    for k in range(0, 25): x, z = roof(k / 24, .1); r.box((x, D / 2, z), (.07, D, .07), 'paintmetal', IRON, 0)
    for k in range(-9, 10): x = CX + k * 2; r.box((x, D, (2.4 + SP + HT * sqrt(max(0, 1 - (k / 10) ** 2))) / 2), (.08, .10, SP + HT * sqrt(max(0, 1 - (k / 10) ** 2)) - 2.4), 'paintmetal', IRON, 0)
    for z in range(4, 23, 2): w = HW if z < SP else HW * sqrt(max(0, 1 - ((z - SP) / HT) ** 2)); r.box((CX, D, z), (2 * w, .08, .08), 'paintmetal', IRON, 0)
r.grid(lambda u, v: (roof(u, -.25)[0], D * v, roof(u, -.25)[1]), 40, 1, 'glaze', '#bfe0f2', light='sky')
r.mesh([(CX - HW - .2, D + .3, 2.4), (CX + HW + .2, D + .3, 2.4)] + [(CX + (HW + .2) * cos(pi * k / 30), D + .3, SP + (HT + .2) * sin(pi * k / 30)) for k in range(31)], [tuple(range(33))], 'glaze', '#d4ecf4', light='sky')
for s in (-1, 1): r.mesh([(CX + s * HW, 0, 2.4), (CX + s * HW, D, 2.4), (CX + s * HW, D, SP), (CX + s * HW, 0, SP)], [(0, 1, 2, 3)], 'glaze', '#c8e4f0', light='sky')
# trees at the back and sides; the pear from a ship; the lemon from another
with r.to('V'):
    for i, (x, y, h, p, f) in enumerate([(-79, 17, 9, 'green', None), (-72.5, 20, 11, 'green', None), (-61, 20.5, 10, 'green', None), (-53, 19, 11.5, 'green', None), (-47.5, 14, 8, 'green', None), (-80.5, 9.5, 6, 'green', None), (-56.4, 9.4, 6.4, 'pear', ('pear', 70, 1.5))]):
        with r.at(T(x, y, lawn(x, y)), Rot(i)): tree(r, 50 + i, h, 2.6, p, 9000 if h > 7 else 8000, f, leaf=2.2 if h > 7 else 1.25)
    with r.at(T(-70.6, 7.5, .80), Rot(1.0)): tree(r, 91, 2.5, 2.1, 'lemon', 2600, ('lemon', 34, 1.5), leaf=.72)
    S = [(x, y) for x, y in ((q.uniform(CX - HW, CX + HW), q.uniform(0.1, D)) for _ in range(5200)) if abs(y - path(x)) > 1.35]; tufts(r, [(x, y, lawn(x, y)) for x, y in S], q, h=(.08, .26))
    for cx, cy, w, cols in ((-76, 9.2, 2.4, ('#e86a5a', '#f29a7a', '#f8d8c0')), (-64.2, 10.4, 3.2, ('#7a6ad0', '#a890e8', '#e8e0ff')), (-50.5, 8.6, 2.2, ('#f8d048', '#f8f0d0', '#f0a838')), (-59, 1.6, 3.0, ('#f29ab8', '#f8e0e8', '#d85a88')), (-74, 1.6, 3.4, ('#f8f4e8', '#f8d048', '#a8c8f0')), (-48.5, 2.0, 2.2, ('#e8503c', '#f8a878', '#ffffff'))):
        P_ = [(cx + q.gauss(0, w * .5), cy + q.gauss(0, .55)) for _ in range(900)]; P_ = [(x, y) for x, y in P_ if abs(y - path(x)) > 1.45 and CX - HW < x < CX + HW and .05 < y]; H = [q.uniform(.22, .55) for _ in P_]; tufts(r, [(x, y, lawn(x, y)) for x, y in P_], q, h=(.25, .5)); blooms(r, [(x, y, lawn(x, y) + h) for (x, y), h in zip(P_, H)], q, cols, .085)
with r.to('B', 1.5), r.at(T(-70.6, 7.5, .10)):      # the lemon tree's pot
    r.lathe([(0, 0), (.30, 0), (.33, .03), (.42, .60), (.46, .61), (.47, .70), (.42, .72), (.40, .64), (0, .62)], 'brick', '#ffb488', n=48); r.lathe_at((0, 0, .60), [(.40, 0), (0, .06)], 'soot', '#6a4a34', n=24)
with r.to('B', 1.5), r.at(T(-65.2, path(-65.2) + 1.95, .10)):       # a railway platform bench
    G_ = '#2f6a58'
    for k in range(6): r.box((0, -.22 + k * .085, .45 + .004 * abs(k - 2.5)), (2.1, .070, .026), 'oak', '#d8a060', .006, grain='long')
    for k in range(5): r.box((0, .27 + k * .028, .56 + k * .098), (2.1, .024, .074), 'oak', '#d8a060', .006, grain='long')
    for s in (-1, 0, 1):
        x = s * .98; r.tube([(x, -.27, 0), (x, -.20, .12), (x, -.24, .42), (x, .22, .43), (x, .31, .62), (x, .40, 1.02)], .022, 'paintmetal', G_, n=10); r.tube([(x, .20, .43), (x, .24, .2), (x, .36, 0)], .022, 'paintmetal', G_, n=10)
        if s: r.tube([(x, -.24, .42), (x, -.31, .58), (x, -.22, .69), (x, .05, .70), (x, .30, .64)], .020, 'paintmetal', G_, n=10)
    r.box((0, .405, 1.03), (.9, .02, .13), 'glaze', '#f4f0e4', .004)
    with r.at(T(0, .39, .995)): r.text('FARROW HALT', .085, 'soot', depth=.006)
with r.to('B', 1.0):        # a stone basin with still water; wheelbarrow
    with r.at(T(-51.2, 6.2 + 4.8, .1)): pass
    with r.at(T(-59.6, path(-59.6) + 2.4, .12), Rot(.5)): r.box((0, 0, .42), (.62, .8, .06), 'paintmetal', '#4a7a5a', .02); [r.box((s * .33, 0, .55), (.04, .84, .28), 'paintmetal', '#4a7a5a', .01) for s in (-1, 1)]; [r.box((0, s * .42, .55), (.66, .04, .28), 'paintmetal', '#4a7a5a', .01) for s in (-1, 1)]; [r.tube([(s * .24, -.4, .40), (s * .28, .75, .52), (s * .28, 1.05, .56)], .02, 'oak', '#d8a060', n=8) for s in (-1, 1)]; [r.tube([(s * .24, .3, .40), (s * .26, .38, 0)], .016, 'paintmetal', '#3a3a38', n=8) for s in (-1, 1)]; r.lathe_at((-.03, -.62, .19), [(.15, 0), (.19, .01), (.19, .05), (.15, .06)], 'soot', n=26, rot=(pi / 2, 'Y')); r.box((0, 0, .58), (.58, .76, .16), 'litter', '#a88060', .07, seg=3)
with r.to('V'):
    for x in (-82, -46):       # tall lamps for the evening
        r.tube([(x, 6.4, 0), (x, 6.4, 3.3)], .045, 'paintmetal', '#2f5a4c', n=10); r.lathe_at((x, 6.4, 3.3), [(0, 0), (.14, .06), (.19, .2), (.14, .34), (0, .40)], 'glaze', '#ffe0b0', n=20, light='lamp')
r.probe((-64, 5, 3.2), (CX - HW, 0, 0), (CX + HW, D, SP + HT * .7))
r.light('SUN', 'day', (0, 0, 30), 5.0, kelvin(4700), aim=(0, 0, 0), angle=.03).matrix_world = (Vector((-.52, .55, -1)).to_track_quat('-Z', 'Y')).to_matrix().to_4x4()
r.glows('sky', 'day', 1.25, 1.5); r.glows('lamp', 'glow', 60, 9); r.meta['cell'] = 20
r.main(dict(a=dict(pos=(-64.5, -12, 4.2), aim=(-65, 7, 1.7), fov=48, size=(960, 540), spp=16), b=dict(pos=(-64, -34, 11), aim=(-64, 5, 10), fov=66, size=(960, 540), spp=16)), 2048, 32)
