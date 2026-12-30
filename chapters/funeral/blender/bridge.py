"""6. The bridge: one curved window, one chair."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
r = Room('bridge', ['planet', 'dials'], 31)
RW, AW, HT, SILL, HEAD = 12.5, radians(52), 4.3, .72, 3.65; XS, YS_ = RW * sin(AW), RW * cos(AW); WAL = '#e8bc98'
PO = lambda a, q, z=0: (q * sin(a), q * cos(a), z)
arcpts = lambda q, z, n=48, a0=-AW, a1=AW: [PO(a0 + (a1 - a0) * i / n, q, z) for i in range(n + 1)]
def fan(z, mat, tint, q0=0, flip=False, n=48, q1=RW + .4): pass
# floor: oak boards, a brass ring let into them round the chair
CH = (0, 6.6)
with r.to('B', 1.5):
    x = -10
    while x < 10:
        w = .14; ylim = lambda x: sqrt(max(0, (RW + .3) ** 2 - x * x)); y = -.1 - R.uniform(0, 1.6); top = ylim(max(abs(x), abs(x + w)))
        while y < top:
            L = min(R.uniform(1.6, 2.8), top - y); r.box((x + w / 2, y + L / 2, -.02), (w - .004, L - .004, .04), 'oak', R.choice(['#d8b48a', '#c9a276', '#e2c096', '#bf966c', '#d0aa80']), .0025, seg=1, grain='long'); y += L
        x += w
with r.to('V'):
    for q in (1.35, 1.47): r.tube([(CH[0] + q * cos(a), CH[1] + q * sin(a), .0) for a in [6.283 * k / 90 for k in range(90)]], .008, 'brass', closed=True, n=6)
    for k in range(32): a = k * pi / 16; L = .10 if k % 4 else .24; r.tube([(CH[0] + 1.35 * cos(a), CH[1] + 1.35 * sin(a), 0), (CH[0] + (1.35 - L) * cos(a), CH[1] + (1.35 - L) * sin(a), 0)], .006, 'brass', n=5)
# walls: walnut panels above a skirting, brass picture rail
def panelled(L, tint=WAL, holes=()):
    """a wall along local x from 0 to L, facing -y, with doorways [(centre, width, height)]"""
    r.plate([(0, 0), (L, 0), (L, HT), (0, HT)], [[(c - w / 2, -.02), (c + w / 2, -.02), (c + w / 2, h - .35)] + [(c + (w / 2) * cos(pi * i / 14), h - .35 + .35 * sin(pi * i / 14)) for i in range(1, 14)] + [(c - w / 2, h - .35)] for c, w, h in holes], .12, 'walnut', '#c89c7a')
    n = max(1, round(L / 1.05)); w = L / n
    for i in range(n):
        x = (i + .5) * w
        if any(abs(x - c) < ww / 2 + w / 2 + .02 for c, ww, h in holes): continue
        for z, h in ((.58, .72), (1.98, 1.72), (3.45, .86)):
            r.sweep([(0, 0), (.035, 0), (.035, .012), (.012, .030), (0, .030)], [(x - w / 2 + .10, 0, z - h / 2), (x + w / 2 - .10, 0, z - h / 2), (x + w / 2 - .10, 0, z + h / 2), (x - w / 2 + .10, 0, z + h / 2)], 'walnut', WAL, closed=True, side=lambda i: (0, -1, 0)) if 0 else [r.box((x + a, -.012, z + b), (sx, .026, sz), 'walnut', WAL, .008, grain='long') for a, b, sx, sz in ((0, h / 2, w - .20, .035), (0, -h / 2, w - .20, .035), (w / 2 - .1, 0, .035, h), (-w / 2 + .1, 0, .035, h))]
            r.box((x, -.004, z), (w - .30, .012, h - .10), 'walnut', '#f0c8a4', .004, grain='long')
    segs = []; x0 = 0
    for c, ww, h in sorted(holes): segs.append((x0, c - ww / 2 - .14)); x0 = c + ww / 2 + .14
    segs.append((x0, L)); [r.box(((a + b) / 2, -.02, .09), (b - a, .04, .18), 'walnut', '#a87c5c', .008) for a, b in segs]; r.box((L / 2, -.02, 3.0), (L, .035, .03), 'brass', bevel=.006); r.box((L / 2, -.06, HT - .07), (L, .14, .14), 'walnut', WAL, .03)
    for c, ww, h in holes:
        for s in (-1, 1): r.box((c + s * (ww / 2 + .07), -.03, (h - .3) / 2), (.13, .08, h - .3), 'walnut', '#f0c8a4', .012)
        r.tube([(c + (ww / 2 + .07) * cos(pi * i / 20), -.03, h - .35 + .42 * sin(pi * i / 20)) for i in range(21)], .06, 'walnut', '#f0c8a4', n=8)
DX = 6.0
with r.to('A'):
    with r.at(T(XS, 0, 0), Rot(pi)): panelled(2 * XS, holes=[(XS - DX, 1.0, 2.35), (XS, 1.7, 2.8)])
    with r.at(T(-XS, 0, 0), Rot(pi / 2)): panelled(YS_ + .1)
    with r.at(T(XS, YS_ + .1, 0), Rot(-pi / 2)): panelled(YS_ + .1)
    # sill, head and the ceiling: ribs running to the window, dark blue between them, brass stars
    r.sweep([(-.05, 0), (.30, 0), (.30, SILL), (-.05, SILL)], arcpts(RW, 0), 'walnut', '#c89c7a', side=lambda i: PO(-AW + 2 * AW * i / 48, 1)); r.sweep([(-.05, HEAD), (.35, HEAD), (.35, HT + .1), (-.05, HT + .1)], arcpts(RW, 0), 'walnut', '#c89c7a', side=lambda i: PO(-AW + 2 * AW * i / 48, 1))
    r.sweep([(-.10, SILL - .02), (.32, SILL - .02), (.32, SILL + .03), (-.10, SILL + .03)], arcpts(RW, 0), 'brass', side=lambda i: PO(-AW + 2 * AW * i / 48, 1)); r.sweep([(-.08, HEAD - .03), (.32, HEAD - .03), (.32, HEAD + .03), (-.08, HEAD + .03)], arcpts(RW, 0), 'brass', side=lambda i: PO(-AW + 2 * AW * i / 48, 1))
    r.grid(lambda u, v: ((lambda x: (x, -.1 + (sqrt((RW + .3) ** 2 - x * x) + .1) * v, HT))(-10 + 20 * u)), 20, 14, 'plaster', '#2c4668', flip=True)
    for k in range(-7, 8):
        a = k * AW / 7; e = PO(a, RW + .1, HT - .09); b = (e[0] * .06, 0, HT - .09) if abs(a) < .75 else (e[0] - (e[1]) * tan(a) * .55, 0, HT - .09); r.tube([b, e], .0, 'walnut') if 0 else r.sweep([(-.07, -.12), (.07, -.12), (.09, .1), (-.09, .1)], [(e[0] * .35, 0, HT - .05), e], 'walnut', WAL)
    for q in (4.2, 8.4): r.sweep([(-.06, -.08), (.06, -.08), (.08, .1), (-.08, .1)], [p for p in arcpts(q, HT - .05, 30, -1.45, 1.45)], 'walnut', WAL)
    # behind the two doors
    for cx, w, dep in ((0, 1.7, 2.4), (DX, 1.0, 2.6)):
        for s in (-1, 1): r.box((cx + s * (w / 2 + .12), -.12 - dep / 2, 1.4), (.2, dep, 3.0), 'walnut' if cx == 0 else 'plaster', '#c89c7a' if cx == 0 else '#b8b0a0', 0)
        r.box((cx, -.12 - dep / 2, -.06), (w + .1, dep, .12), 'oak', '#b89068', 0); r.box((cx, -.12 - dep / 2, 2.95), (w + .4, dep, .2), 'plaster', '#8a8478', 0); r.box((cx, -.15 - dep, 1.4), (w + .3, .1, 3), 'soot', bevel=0)
with r.to('V'):
    for k in range(9): a = -AW + 2 * AW * k / 8; r.sweep([(-.028, -.05), (.028, -.05), (.028, .12), (-.028, .12)], [PO(a, RW + .06, SILL), PO(a, RW + .06, HEAD)], 'brass', side=lambda i, a=a: (cos(a), -sin(a), 0))
    q = random.Random(9); stars = [(q.uniform(-9, 9), q.uniform(.4, 12)) for _ in range(300)]; stars = [(x, y) for x, y in stars if hypot(x, y) < 12]
    for x, y in stars: s = q.choice((.012, .016, .022, .034)); r.mesh([(x + s * (1 if k % 2 == 0 else .38) * cos(k * pi / 4), y + s * (1 if k % 2 == 0 else .38) * sin(k * pi / 4), HT - .004) for k in range(8)], [tuple(reversed(range(8)))], 'brass')
    for _ in range(26):       # a few constellations
        i = q.randrange(len(stars)); a = stars[i]; near_ = sorted(stars, key=lambda b: hypot(a[0] - b[0], a[1] - b[1]))[1:4]
        for b in near_[:2]: r.tube([(a[0], a[1], HT - .004), (b[0], b[1], HT - .004)], .0022, 'brass', n=3, caps=False)
# ---- the consoles: two crescents under the glass
def dial(rad, val, tint, k=9, face='#fbf4e2'):
    with r.at(Rot(pi / 2, 'X')): r.lathe([(0, -.01), (rad * 1.18, -.01), (rad * 1.18, .012), (rad * 1.06, .018), (rad, .010), (rad, .002)], 'brass', n=26); r.lathe([(0, .003), (rad, .003)], 'glaze', tint, n=26, solid=False, light='dial', smooth=False)
    a0, a1 = radians(225), radians(-45)
    for i in range(k): a = a0 + (a1 - a0) * i / (k - 1); r.tube([(rad * .92 * cos(a), -.0045, rad * .92 * sin(a)), (rad * .74 * cos(a), -.0045, rad * .74 * sin(a))], .0014, 'soot', '#111111', n=3, caps=False)
    a = a0 + (a1 - a0) * val; r.tube([(-rad * .2 * cos(a), -.007, -rad * .2 * sin(a)), (rad * .8 * cos(a), -.007, rad * .8 * sin(a))], lambda t: .0035 - .0025 * t, 'soot', '#111111', n=4)
def console(a0, a1):
    n = 6; da = (a1 - a0) / n
    prof = [(0, 0), (-.62, 0), (-.62, .12), (-.70, .14), (-.70, .82), (-.66, .88), (-.12, 1.10), (0, 1.10)]
    r.sweep(prof, arcpts(RW - .18, 0, 24, a0, a1), 'walnut', '#d8ac88', side=lambda i: PO(a0 + (a1 - a0) * i / 24, 1)); r.sweep([(-.715, .84), (-.655, .84), (-.655, .90), (-.715, .90)], arcpts(RW - .18, 0, 24, a0, a1), 'brass', side=lambda i: PO(a0 + (a1 - a0) * i / 24, 1))
    tl = atan2(.22, .54)
    for i in range(n):
        a = a0 + (i + .5) * da; w = (RW - .6) * abs(da)
        with r.at(T(*PO(a, RW - .18 - .39, .99)), Rot(-a), Rot(tl, 'X'), T(0, 0, .004)):       # local plane: x along, y up the slope
            r.box((0, 0, .002), (w - .06, .50, .008), 'soot', '#8a9088', .003); r.box((0, 0, .001), (w - .02, .54, .006), 'brass', bevel=.002)
            with r.at(T(0, 0, .006), Rot(-pi / 2, 'X')):
                k = R.choice((3, 4)); xs = [(j + .5) / k * (w - .16) - (w - .16) / 2 for j in range(k)]
                for x in xs:
                    with r.at(T(x, 0, .10)): dial(R.choice((.075, .085, .095)), R.choice((0, 0, 0, 0, .02, .5)), R.choice(['#ffc27a', '#ffd098', '#ffb868', '#b8e0a0']))
                m = 9
                for j in range(m):
                    x = (j + .5) / m * (w - .2) - (w - .2) / 2
                    with r.at(T(x, 0, -.10)): 
                        with r.at(Rot(pi / 2, 'X')): r.lathe([(0, 0), (.014, 0), (.012, .006), (.006, .008), (0, .008)], 'brass', n=10); r.tube([(0, 0, .006), (0, .012, .030)], lambda t: .003 + .002 * t, 'brass', n=7)
                    if R.random() < .45:
                        with r.at(T(x, 0, -.055), Rot(pi / 2, 'X')): r.lathe([(.007, 0), (.006, .004), (0, .006)], 'glaze', R.choice(['#ff6a3a', '#ffc060', '#8fd07a']), n=8, light='pip')
                    r.box((x, -.001, -.145), (.05, .002, .014), 'paper', '#f0e8d0', 0)
with r.to('B', 1.8): console(-AW + .04, -.20); console(.20, AW - .04)
# the log and the mug, on the end of the right-hand console: a flat top
with r.to('B', 3):
    with r.at(T(*PO(.135, RW - .62, 0)), Rot(-.135)):
        r.box((0, 0, .46), (.86, .62, .92), 'walnut', '#d8ac88', .012); r.box((0, 0, .935), (.92, .68, .035), 'walnut', '#f0c8a4', .012)
        with r.at(T(-.10, -.04, .953), Rot(.10)):
            r.box((0, 0, .008), (.50, .34, .010), 'cloth', '#4a2a22', .003)
            for s in (-1, 1): r.grid(lambda u, v, s=s: (s * .24 * u, -.16 + .32 * v, .016 + .022 * sin(pi * min(1, u * 1.15)) ** .6 * (1 - u * .5)), 10, 4, 'paper', '#fbf2dc', flip=s < 0); r.box((s * .121, 0, .014), (.24, .32, .010), 'paper', '#e8dcc0', .002)
            zt = lambda x: .0175 + .022 * sin(pi * min(1, abs(x) / .24 * 1.15)) ** .6 * (1 - abs(x) / .48)
            for s in (-1, 1):
                for k in range(12):
                    if s > 0 and k > 4: continue
                    y = .125 - k * .022; q_ = random.Random(k + 40 * s); x = .035 if s > 0 else -.215
                    if s > 0 and k == 4: continue
                    while x < (.20 if s > 0 else -.045):
                        L = q_.uniform(.012, .034); xa, xb = x, min(x + L, .21 if s > 0 else -.03); r.mesh([(xa, y - .0016, zt(xa) + .0006), (xb, y - .0016, zt(xb) + .0006), (xb, y + .0016, zt(xb) + .0006), (xa, y + .0016, zt(xa) + .0006)], [(0, 1, 2, 3)], 'soot', '#1a2238'); x += L + .008
            with r.at(T(.125, .036, zt(.125) + .0012), Rot(-.07, 'Y'), Rot(-pi / 2, 'X')): r.text('1098. All ashore.', .024, 'soot', '#1a2238', .0004)
            r.tube([(.10, -.09, .042), (.225, -.045, .034)], lambda t: .0045 if t > .12 else .001 + .029 * t, 'soot', '#7a2a1a', n=8)
        with r.at(T(.30, .10, .953)):
            r.lathe([(0, .003), (.036, .003), (.040, .008), (.041, .085), (.043, .088), (.039, .088), (.038, .012), (0, .010)], 'paintmetal', '#e8e6dc', n=28); r.tube([(.040, 0, .070), (.066, 0, .066), (.070, 0, .040), (.040, 0, .022)], .0045, 'paintmetal', '#e8e6dc', n=8); r.tube([(.0415 * cos(a), .0415 * sin(a), .087) for a in [6.283 * k / 28 for k in range(28)]], .0022, 'paintmetal', '#2f4a7a', closed=True, n=6); r.lathe([(0, .0105), (.034, .0105)], 'soot', '#5a3a22', n=20, solid=False)
# ---- the chair: worn leather, one arm mended with tape
with r.at(T(CH[0], CH[1], 0), Rot(.12)), r.to('B', 3):      # faces +y, a little off
    LE = '#7a4326'
    r.lathe([(0, 0), (.30, 0), (.30, .02), (.10, .05), (.055, .09), (.05, .34), (.09, .38), (.16, .40), (0, .40)], 'paintmetal', '#5a5e5a', n=30); [r.lathe([(0, 0), (.02, 0), (.02, .03), (0, .03)], 'brass', n=8) if 0 else r.box((.25 * cos(a), .25 * sin(a), .028), (.035, .035, .03), 'soot', bevel=.005) for a in [k * pi / 3 for k in range(6)]]
    r.box((0, 0, .45), (.60, .58, .10), 'cloth', LE, .045, seg=4); r.grid(lambda u, v: ((u - .5) * .50, (v - .5) * .48, .505 + .035 * (1 - (2 * u - 1) ** 4) * (1 - (2 * v - 1) ** 4) - .018 * math.exp(-((u - .5) ** 2 + (v - .45) ** 2) * 14)), 14, 14, 'cloth', '#b07a50')
    with r.at(T(0, -.27, .50), Rot(.16, 'X')):
        r.box((0, -.05, .36), (.58, .11, .74), 'cloth', LE, .05, seg=4)
        for x in (-.19, 0, .19): r.grid(lambda u, v, x=x: (x + (u - .5) * .17, .012 + .028 * (1 - (2 * u - 1) ** 4) * (1 - (2 * v - 1) ** 6), .06 + .60 * v), 8, 14, 'cloth', '#8f5532', flip=True)
        r.box((0, .0, .80), (.36, .11, .15), 'cloth', LE, .045, seg=4)
    for s in (-1, 1):
        r.tube([(s * .30, -.18, .42), (s * .37, -.18, .50), (s * .37, -.18, .68)], .018, 'paintmetal', '#5a5e5a', n=8); r.tube([(s * .30, .16, .42), (s * .37, .16, .50), (s * .37, .16, .68)], .018, 'paintmetal', '#5a5e5a', n=8); r.box((s * .37, -.01, .705), (.085, .48, .06), 'cloth', LE, .026, seg=4)
    for k in range(5): r.box((.37, .08 + k * .036, .705), (.094, .040, .068), 'soot', '#1c1c1c', .026, seg=3, rot=.05 * (-1) ** k)
    with r.at(T(.01, -.02, .545), Rot(.2)): r.grid(lambda u, v: ((lambda a, b: (.20 * a, .19 * b, .022 * sqrt(max(0, (1 - a ** 6) * (1 - b ** 6)))))(2 * u - 1, 2 * v - 1)), 16, 16, 'cloth', '#6a7f8a')
# ---- the engine telegraph
TX, TY = 1.05, 7.35; SEG = ['FULL', 'HALF', 'SLOW', 'STOP', 'STAND BY', 'ASTERN', 'FINISHED|WITH|ENGINES']; DA = radians(43); TZ = 1.17
with r.at(T(TX, TY, 0), Rot(-.18)), r.to('B', 3.4):
    r.lathe([(0, 0), (.17, 0), (.17, .025), (.10, .05), (.065, .09), (.055, .20), (.052, .80), (.075, .86), (.075, .90), (.05, .93), (0, .93)], 'brass', n=34)
    with r.at(T(0, 0, TZ), Rot(pi / 2, 'X')):
        r.lathe([(0, -.075), (.20, -.075), (.225, -.055), (.225, .055), (.205, .072), (.195, .062), (0, .062)], 'brass', n=48); r.lathe([(0, .0635), (.193, .0635)], 'paper', '#fbf7ea', n=48, solid=False, smooth=False)
    for i, tx in enumerate(SEG):
        a = pi / 2 - (i - 3) * DA; tt = tx.split('|')
        with r.at(T(0, -.0645, TZ), Rot(-(a - pi / 2), 'Y')):
            for j, w in enumerate(tt):
                with r.at(T(0, 0, .148 - .021 * j if len(tt) > 1 else .135)): r.text(w, .021 if len(tt) > 1 else min(.034, .19 / len(w) * 1.0), 'soot', '#8a1c14' if len(tt) > 1 else '#161616', .0008)
        b = a + DA / 2; r.tube([(.062 * cos(b), -.0648, TZ + .062 * sin(b)), (.192 * cos(b), -.0648, TZ + .192 * sin(b))], .0012, 'soot', '#161616', n=3, caps=False)
with r.at(T(TX, TY, 0), Rot(-.18), T(0, -.066, TZ)), r.part('lever'):
    with r.at(Rot(pi / 2, 'X')): r.lathe([(0, 0), (.040, 0), (.036, .014), (.018, .020), (0, .021)], 'brass', n=24)
    r.box((0, -.006, .055), (.012, .004, .075), 'brass', bevel=.0015, taper=.3); r.tube([(0, -.012, .0), (0, -.030, .10), (0, -.022, .235), (0, -.018, .29)], .009, 'brass', n=10); r.lathe([(0, .285), (.018, .29), (.022, .32), (.018, .375), (.010, .39), (0, .392)], 'walnut', '#d09a70', n=18)
r.conduit([(DX - .75, .03, .012), (DX - .75, 1.2, .012), (TX + .0, 1.2, .012), (TX, TY - .02, .012)])
# ---- builder's plate, on the panel beside the small door
with r.at(T(DX - 1.0, .02, 1.55), Rot(pi)), r.to('B', 4):
    el = lambda q: [(1.55 * q * cos(6.283 * k / 60), q * sin(6.283 * k / 60)) for k in range(60)]
    with r.at(T(0, -.006, 0)): r.plate(el(.122), [], .006, 'brass', bevel=.0015)
    r.tube([(x, -.007, z) for x, z in el(.112)], .0022, 'brass', closed=True, n=6)
    for z, tx, s in ((.034, 'HULL 9', .036), (-.012, 'NO TROUBLE AT ALL', .0225)):
        with r.at(T(0, -.0075, z)): r.text(tx, s, 'soot', '#2a2016', .0012, space=1.08)
    for sx in (-1, 1): 
        with r.at(T(sx * .165, -.006, 0), Rot(pi / 2, 'X')): r.lathe([(.008, 0), (.007, .004), (0, .006)], 'copper', '#5aa88a', n=12)
# ---- speaking tubes on the left wall, flag locker, chart table, clock
with r.at(T(-XS + .02, 2.1, 0), Rot(pi / 2)), r.to('B', 2):
    for i, tx in enumerate(('BOAT HALL', 'ROW', 'ORCHARD', 'CISTERN', 'STACKS', 'CUPBOARD')):
        x = i * .24
        r.tube([(x, -.05, 3.0), (x, -.05, 1.62), (x, -.09, 1.52), (x, -.17, 1.50)], .020, 'brass', n=12)
        with r.at(T(x, -.17, 1.50), Rot(pi / 2, 'X')): r.lathe([(.020, 0), (.028, .02), (.048, .045), (.052, .048), (.044, .046), (.018, .012)], 'brass', n=22, solid=False); r.lathe([(0, .030), (.030, .030), (.026, .045), (.008, .055), (0, .055)], 'walnut', '#d09a70', n=16)
        r.box((x, -.03, 1.36), (.17, .008, .035), 'paper', '#fbf2dc', .001)
        with r.at(T(x, -.0345, 1.352)): r.text(tx, .019, 'soot', '#161616', .0006)
with r.at(T(-6.2, 3.6, 0), Rot(.35)), r.to('B', 2):
    r.box((0, 0, .88), (1.9, 1.15, .05), 'walnut', '#f0c8a4', .012); [r.box((sx * .82, sy * .46, .43), (.09, .09, .86), 'walnut', '#d8ac88', .012) for sx in (-1, 1) for sy in (-1, 1)]; r.box((0, 0, .74), (1.75, 1.0, .20), 'walnut', '#d8ac88', .01); [r.box((x, -.505, .74), (.50, .02, .15), 'walnut', '#f0c8a4', .006) or r.tube([(x - .05, -.52, .74), (x - .04, -.55, .73), (x + .04, -.55, .73), (x + .05, -.52, .74)], .006, 'brass', n=6) for x in (-.56, 0, .56)]
    r.grid(lambda u, v: ((u - .5) * 1.3, (v - .5) * .85, .9075 + .02 * max(0, abs(u - .5) * 2 - .85) / .15), 30, 4, 'paper', '#efe4c6')
    for q in (.10, .19, .29, .36): r.tube([(-.1 + q * 1.4 * cos(a), .02 + q * .9 * sin(a), .9095) for a in [6.283 * k / 60 for k in range(60)]], .0012, 'soot', '#3a4a6a', closed=True, n=3)
    r.tube([(-.62, -.36, .9095), (-.3, -.2, .9095), (.05, .02, .9095), (.26, .16, .9095)], .0018, 'soot', '#a83a22', n=3); r.lathe([(0, .91), (.03, .912), (.028, .94), (0, .945)], 'brass', n=20)
    for k in range(4): r.tube([(-.6 + .1 * k, .47 - .05 * k, .94 + .0 * k), (.55, .47 - .05 * k + .02, .94)], .026, 'paper', '#e8dab4', n=12)
with r.at(T(-3.0, .02, 2.05), Rot(pi)), r.to('B', 2.6):
    with r.at(Rot(pi / 2, 'X')): r.lathe([(0, 0), (.21, 0), (.23, .02), (.23, .06), (.205, .075), (.195, .06), (.195, .035), (0, .035)], 'brass', n=44); r.lathe([(0, .036), (.194, .036)], 'paper', '#fbf7ea', n=40, solid=False, smooth=False)
    for k in range(12): a = k * pi / 6; r.tube([(.175 * cos(a), -.038, .175 * sin(a)), (.148 * cos(a), -.038, .148 * sin(a))], .0035, 'soot', '#111111', n=4)
    for a, L, w in ((radians(90 - 290), .10, .006), (radians(90 - 246), .15, .004)): r.tube([(-.02 * cos(a), -.042, -.02 * sin(a)), (L * cos(a), -.042, L * sin(a))], w, 'soot', '#111111', n=5)
# ---- light: the lit edge of the planet, low and to the left; the dials
r.light('AREA', 'planet', (-7, 21, .2), 5200, '#a8c8ff', 13, aim=(1, 4, 1.4), size_y=4); r.light('AREA', 'planet', (-10, 17, 1.0), 1500, '#ffe2c0', 3, aim=(3, 2, 1.0), size_y=1.2)
for s in (-1, 1):
    for k in range(6): a = s * (.26 + k * .115); r.light('AREA', 'dials', PO(a, RW - .62, 1.14), 1.6, '#ffb868', .9, aim=PO(a, RW - 2.2, 1.9), size_y=.3)
r.glows('dial', 'dials', .5, 1.1); r.glows('pip', 'dials', .5, 6)
r.probe((0, 6.5, 1.7), (-9.8, 0, 0), (9.8, 12.5, HT)); r.probe((5, 2.5, 1.7), (-9.8, 0, 0), (9.8, 12.5, HT))
r.meta.update(cell=2.2, window=dict(arc=[0, 0], rad=RW + .1, half=AW, sill=SILL, head=HEAD), path=[[0, -.6, 0, .55], [0, 1.2, 0, .7], [0, 4.6, 0, 1.3], [0, 5.2, 0, 1.6], [0, 10.6, 0, .8], [0, 4.6, 0, 1.3], [DX, 3.4, 0, .9], [DX, -.6, 0, .30]])
if __name__ == '__main__': r.main(dict(
    a=dict(pos=(0, .6, 1.65), aim=(0, 12, 1.5), fov=85, exposure=1), b=dict(pos=(.25, 5.6, 1.6), aim=(1.0, 7.3, 1.1), fov=55, exposure=1), c=dict(pos=(1.2, 10.6, 1.6), aim=(1.55, 11.8, .95), fov=50, exposure=1), d=dict(pos=(0, 9, 1.65), aim=(-2, 0, 2.2), fov=90, exposure=1.5),
    e=dict(pos=(-4.2, 5.2, 1.7), aim=(-9.5, 2.2, 1.5), fov=75, exposure=1.5), f=dict(pos=(4.6, 1.5, 1.6), aim=(5.0, 0, 1.5), fov=60, exposure=2)))
