"""Cut the paper for the storybook's pop-ups.

    python tools/popup.py storybook/paper.json

A page is 1 wide. Every fold is a V across the gutter: `g` is where it sits (-0.7 far edge, 0.7 near edge),
`b` how far it is bent. A fold holds sheets, back to front; x runs across both pages, y is up.
"""
import sys, json, math
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, Point, LineString, box
from shapely.ops import unary_union as U
from shapely import affinity as A

R = np.random.RandomState(4)
def P(*p): return Polygon(p).buffer(0)
def cut(s, r=.004): return s.buffer(-r).buffer(2 * r).buffer(-r)          # scissors don't make perfect corners
def at(s, x=0, y=0, k=1, a=0): return A.translate(A.rotate(A.scale(s, k, k, origin=(0, 0)), a, origin=(0, 0)), x, y)
def flip(s): return A.scale(s, -1, 1, origin=(0, 0))
def disc(x, y, r): return Point(x, y).buffer(r, 48)
def ell(x, y, a, b): return A.translate(A.scale(Point(0, 0).buffer(1, 48), a, b), x, y)
def ridge(x0, x1, f, n=90, base=0): x = np.linspace(x0, x1, n); return Polygon([(x0, base)] + [(q, max(base + .01, f(q))) for q in x] + [(x1, base)]).buffer(0)
def wave(seed, *amp):
    r = np.random.RandomState(seed); ph = r.uniform(0, 6.28, len(amp)); return lambda x: sum(a * math.sin(x * 2.6 * 1.9 ** i + ph[i]) for i, a in enumerate(amp))
def star(r, n=5, k=.42): return Polygon([(math.sin(i * math.pi / n) * r * (1 if i % 2 == 0 else k), math.cos(i * math.pi / n) * r * (1 if i % 2 == 0 else k)) for i in range(2 * n)])
def spruce(h, seed=0):
    r = np.random.RandomState(seed); n = 5; s = [box(-.03 * h, 0, .03 * h, .2 * h)]
    for i in range(n): y = h * (.10 + .165 * i); w = h * (.27 - .042 * i); s.append(P((-w, y - .015 * h), (-w * .55, y + .03 * h), (0, y - .005 * h), (w * .55, y + .03 * h), (w, y - .015 * h), (.02 * h, y + h * (.30 if i < n - 1 else .24)), (-.02 * h, y + h * (.30 if i < n - 1 else .24))))
    return U(s)
def snowy(h):
    s = []
    for i in range(5): y = h * (.10 + .165 * i); w = h * (.27 - .042 * i); s.append(P((-w, y - .012 * h), (-w * .55, y + .035 * h), (-w * .1, y + .01 * h), (-.03 * h, y + .15 * h), (-w * .45, y + .10 * h)))
    return U(s)
def person(h, lean=0): return U([A.rotate(U([Polygon([(-.13 * h, 0), (-.10 * h, .55 * h), (-.07 * h, .74 * h), (.07 * h, .74 * h), (.10 * h, .55 * h), (.13 * h, 0)]), disc(0, .86 * h, .105 * h)]), lean, origin=(0, 0))])
SPREADS = []
def spread(**k): SPREADS.append(dict(folds=[], **k)); return SPREADS[-1]
def fold(g, b, *sheets, glow=None): SPREADS[-1]['folds'].append(dict(g=g, b=b, sheets=list(sheets), **({'lamp': glow} if glow else {})))
def sheet(s, color, lit=0, z=None, r=.002): return dict(s=cut(s, r) if r else s, c=color, e=lit, z=z)

# ------------------------------------------------------------ one: the house under the ring
spread(left='#dfe8ef', right='#dfe8ef')
sky = U([Polygon([(-.93, 0), (-.93, .50)] + [(x, .50 + .36 * math.sqrt(max(0, 1 - (x / .93) ** 2))) for x in np.linspace(-.92, .92, 60)] + [(.93, .50), (.93, 0)])])
holes = []
while len(holes) < 78:
    x, y = R.uniform(-.88, .88), R.uniform(.24, .84)
    if sky.buffer(-.03).contains(Point(x, y)) and abs(x) > .014 and all(math.hypot(x - a, y - b) > .05 for a, b, _ in holes): holes.append((x, y, R.uniform(.0035, .010)))
stars = U([at(star(q * 1.5, 4, .35), x, y) if q > .0075 else disc(x, y, q * .7) for x, y, q in holes])
fold(-.56, -.16, sheet(sky.buffer(-.012), '#ffe6b0', 1, r=0), sheet(sky.difference(stars), '#1d3a66', r=0))
arch = ell(0, .06, .70, .80).difference(ell(0, .06, .585, .715)).intersection(box(-1, 0, 1, 1)); land = []
for i in range(46): a = R.uniform(.05, 3.09); q = R.uniform(.86, .99); land.append(at(ell(0, 0, R.uniform(.02, .055), R.uniform(.008, .02)), .70 * q * math.cos(a) * .985, .06 + .80 * q * math.sin(a) * .985, 1, math.degrees(a) + 90))
fold(-.42, -.18, sheet(arch, '#6fc0f5'), sheet(U(land).intersection(arch.buffer(-.012)), '#3f9a72'))
f = wave(3, .085, .05, .028, .012); m = ridge(-.95, .95, lambda x: .27 + f(x) + .20 * abs(x) ** 1.4); j = wave(12, .02, .02, .02, .02, .016)
fold(-.30, -.16, sheet(m, '#4f6f96'), sheet(m.intersection(ridge(-.95, .95, lambda x: 2, base=0).difference(ridge(-.95, .95, lambda x: .235 + f(x) * .55 + .16 * abs(x) ** 1.4 + 1.3 * j(x * 3)))), '#f4f7fa'))
f2 = wave(8, .03, .018, .01); back = [ridge(-.95, .95, lambda x: .075 + f2(x) + .05 * abs(x))]; tr, sn = [], []
for i, x in enumerate(np.r_[np.linspace(-.90, -.36, 8), np.linspace(.30, .92, 9)]): h = R.uniform(.24, .40) * (.8 + .4 * abs(x)); y = .035 + f2(x) * .8; tr.append(at(spruce(h, i), x, y)); sn.append(at(snowy(h), x, y))
fold(-.12, .15, sheet(U(back + tr), '#2c4f5c'), sheet(U(sn), '#eef4f8'), sheet(back[0], '#eaf1f6'))
wall = box(-.20, 0, .20, .165); win = box(-.115, .055, -.03, .125); bars = U([box(-.076, .055, -.069, .125), box(-.115, .087, -.03, .094)]); door = U([box(.05, 0, .12, .125)])
roof = P((-.255, .150), (0, .315), (.255, .150), (.235, .128), (0, .278), (-.235, .128)); gable = P((-.20, .16), (0, .29), (.20, .16)); chim = box(.09, .22, .135, .335)
logs = U([box(-.215, y, .215, y + .0035) for y in np.arange(.026, .27, .028)]).intersection(U([wall, gable]))
fold(.10, .12, sheet(win.buffer(.004), '#ffd27a', 1), sheet(U([wall, gable, chim]).difference(win), '#8a5a3c'), sheet(U([logs.difference(U([win.buffer(.012), door.buffer(.006)])), bars, win.buffer(.010).difference(win)]), '#5f3a26', r=0), sheet(door, '#a83c32'), sheet(U([roof, box(.082, .325, .143, .345)]), '#ffffff'), glow=[-.07, .09, .10])
f3 = wave(5, .014, .010, .005); fence = U([box(x - .006, 0, x + .006, .135) for x in np.linspace(-.86, -.30, 8)] + [LineString([(-.9, y + .006), (-.6, y - .004), (-.27, y + .004)]).buffer(.005) for y in (.075, .110)])
fold(.33, .13, sheet(fence, '#6d4a35'), sheet(U([at(spruce(.36, 40), .66, .02), at(spruce(.27, 41), .84, .02)]), '#2f5a5e'), sheet(U([at(snowy(.36), .66, .02), at(snowy(.27), .84, .02)]), '#ffffff'), sheet(ridge(-.93, .93, lambda x: .040 + f3(x) + .02 * abs(x)), '#ffffff'))

# ------------------------------------------------------------ two: the ship called No Trouble At All
spread(left='#5a2f3f', right='#5a2f3f')
fold(-.56, -.15, sheet(U([Polygon([(-.94, 0), (-.94, .38)] + [(x, .38 + .30 * (1 - (x / .94) ** 2)) for x in np.linspace(-.94, .94, 60)] + [(.94, .38), (.94, 0)])]), '#d9705a'), sheet(disc(.34, .40, .155), '#ffd9a0', 1), sheet(U([ell(x, y, a, .022) for x, y, a in ((-.5, .47, .26), (-.32, .50, .17), (.32, .34, .30), (.50, .37, .20), (-.62, .26, .24), (.08, .22, .22))]), '#f2a184'))
hull = Polygon([(-.90, .34), (-.86, .43), (-.70, .455), (-.52, .46), (-.52, .55), (-.40, .565), (-.40, .66), (-.31, .67), (-.31, .80), (-.24, .82), (-.24, .92), (-.17, .92), (-.17, .80), (-.05, .78), (-.05, .67), (.12, .655), (.12, .56), (.33, .545), (.33, .465), (.62, .45), (.82, .42), (.92, .36), (.84, .27), (.62, .19), (.25, .135), (-.2, .125), (-.58, .17), (-.80, .25)]); legs = U([box(x - .012, 0, x + .012, .22) for x in (-.5, -.17, .17, .5)])
rows = [box(x, y, x + .012, y + .017) for y in np.arange(.205, .90, .036) for x in np.arange(-.88, .90, .026)]; inner = hull.buffer(-.022); lit = [w for w in rows if inner.contains(w) and not (w.bounds[0] < .008 and w.bounds[2] > -.008)]; keep = [w for w in lit if R.rand() < .80]; warm = [w for w in keep if w.bounds[0] > -.30 or R.rand() < .3]
fold(-.30, -.14, sheet(legs, '#241a2e'), sheet(hull.buffer(-.012), '#ffcf7d', .9, r=0), sheet(hull.difference(U(warm)), '#33243f', r=0), sheet(U([LineString([(-.86, .40), (0, .435 if 0 else .43), (.90, .385)]).buffer(.0045), LineString([(-.80, .285), (0, .185), (.80, .29)]).buffer(.004), LineString([(-.205, .92), (-.205, 1.0)]).buffer(.004), box(-.52, .458, .33, .466)]), '#6d4a63', r=0))
def sea(seed, y, amp, n=15):
    s = [box(-.94, 0, .94, y)]
    for i in range(n): x = -.94 + 1.88 * (i + .5) / n; s.append(ell(x, y, .068, amp))
    return U(s).intersection(box(-.94, 0, .94, 1))
def boat(k): return at(U([P((-.10, .045), (.10, .045), (.075, 0), (-.075, 0))]), 0, 0, k)
def crew(k, n): return at(U([at(person(.085 + .015 * (i % 2)), -.055 + .11 * i / max(1, n - 1), .03) for i in range(n)]), 0, 0, k)
def fleet(xs, y, k): return U([at(boat(k), x, y) for x in xs]), U([at(crew(k, 2 + i % 3), x, y) for i, x in enumerate(xs)])
b, c = fleet([-.78, -.52, -.24, .26, .50, .76], .085, .8); fold(-.06, .13, sheet(c, '#1f1830'), sheet(b, '#7d3b3f'), sheet(sea(1, .085, .018, 17), '#8d4a5a'))
b, c = fleet([-.66, -.34, .40, .74], .080, 1.05); fold(.14, .13, sheet(c, '#1f1830'), sheet(b, '#a8553f'), sheet(sea(2, .078, .020, 15), '#743a50'))
b = at(boat(1.5), 0.0, .055); one = at(person(.20), -.055, .10); lamp = U([box(.052, .165, .078, .205), LineString([(-.04, .19), (.065, .232), (.065, .205)]).buffer(.004)])
fold(.36, .12, sheet(one, '#1a1428'), sheet(lamp, '#ffe2a0', 1), sheet(b, '#c96f45'), sheet(sea(3, .058, .020, 13), '#5b2d45'), glow=[.065, .19, .05])

# ------------------------------------------------------------ three: the platform at Farrow, some time before four o'clock
spread(left='#e9d9b0', right='#e9d9b0')
dome = U([ell(0, .42, .92, .46), box(-.90, 0, .90, .42)]); dots = [disc(R.uniform(-.85, .85), R.uniform(.45, .85), R.uniform(.003, .008)) for _ in range(80)]; glow = (.30, .52)
fold(-.56, -.15, sheet(dome, '#12564f'), sheet(U([disc(*glow, .20)]), '#2f7a62'), sheet(disc(*glow, .125), '#d9a441'), sheet(U([d for d in dots if dome.buffer(-.02).contains(d) and d.distance(Point(*glow)) > .21]), '#e8d79a', .5))
def ship3(): return U([ell(0, 0, .165, .042), P((-.12, .02), (-.215, .085), (-.19, 0), (-.215, -.085), (-.12, -.02)), P((.02, .03), (-.06, .115), (-.085, .03)), P((.02, -.03), (-.06, -.115), (-.085, -.03))])
def ports(): return U([disc(x, .004, .0105) for x in np.linspace(-.10, .11, 6)])
two = [(-.52, .70, .95), (.52, .76, .95)]; S = U([at(ship3(), x, y, k, 4) for x, y, k in two]); Q = U([at(ports(), x, y, k, 4) for x, y, k in two]); wires = U([box(x - .005, 0, x + .005, y) for x, y, _ in two]); trail = U([LineString([(x - .20, y - .012 + d), (x - .34, y - .024 + d)]).buffer(.0035) for x, y, _ in two for d in (-.02, 0, .02)])
fold(-.42, -.15, sheet(U([wires, trail]), '#a9792c'), sheet(S.buffer(-.01), '#fff0b8', 1), sheet(S.difference(Q), '#c8432f', r=0))
# the town, as it happens to be this century
rt = np.random.RandomState(21); town, lights = [], []
for x in np.r_[np.linspace(-.88, -.10, 13), np.linspace(.10, .88, 13)]:
    h = .15 + .24 * rt.rand() ** 1.5 * (1.15 - .4 * abs(x)); w = rt.uniform(.026, .040); k = rt.randint(4); town.append(box(x - w, 0, x + w, h))
    town.append([P((x - w, h), (x, h + .06), (x + w, h)), disc(x, h, w), U([box(x - .004, h, x + .004, h + .07), disc(x, h + .07, .009)]), box(x - w * .6, h, x + w * .6, h + .03)][k])
    lights += [box(x + q - .005, y, x + q + .005, y + .012) for q in (-.014, .012) for y in np.arange(.12, h - .02, .032) if rt.rand() < .55]
town = U(town + [box(-.92, 0, .92, .115)]); lights = U(lights)
fold(-.24, -.13, sheet(town.buffer(-.01), '#ffd98a', .9, r=0), sheet(town.difference(lights), '#2c6a70', r=0), sheet(sea(6, .062, .017, 19), '#1f4f5e'))
# the platform: a roof on two posts, a clock, a bench with nobody on it
roof3 = U([box(-.62, .395, .62, .425)] + [P((x - .031, .398), (x + .031, .398), (x, .362)) for x in np.linspace(-.589, .589, 20)] + [P((-.62, .425), (0, .50), (.62, .425))]); posts3 = U([box(x - .012, 0, x + .012, .40) for x in (-.56, .56)] + [LineString([(x, .30), (x + s * .075, .395)]).buffer(.006) for x in (-.56, .56) for s in (-1, 1)])
cx, cy = .13, .285; clock = disc(cx, cy, .058); hands = U([LineString([(cx, cy), (cx + .036 * math.sin(math.radians(a)) * k, cy + .036 * math.cos(math.radians(a)) * k)]).buffer(.0042) for a, k in ((120, .72), (0, 1.15))]); hang = box(cx - .004, .33, cx + .004, .40)
bench = U([box(-.40, .085, -.13, .100), box(-.40, .135, -.13, .150), box(-.40, .165, -.13, .180)] + [box(x - .006, 0, x + .006, .185) for x in (-.38, -.15)]); sign = U([box(.225, .145, .435, .295)] + [box(x - .005, 0, x + .005, .15) for x in (.25, .41)]); times = U([box(.245, y, .245 + w, y + .009) for y, w in ((.262, .10), (.236, .165), (.204, .165))] + [box(.245, .176, .30, .182)])
fold(-.02, .11, sheet(U([posts3, hang]), '#2d3f3a'), sheet(U([roof3, disc(cx, cy, .070)]), '#c8432f'), sheet(clock, '#fff4d6', .6), sheet(hands, '#2d2a26', r=0), sheet(bench, '#8a5a3c'), sheet(sign, '#2d3f3a'), sheet(times, '#f6ecd2', r=0), glow=[cx, cy, .06])
def env(k): w, h = .072 * k, .048 * k; return box(-w, -h, w, h)
def flap(k): w, h = .072 * k, .048 * k; return LineString([(-w, h), (0, -.1 * h), (w, h)]).buffer(.0035 * k)
def letters(pts, g, b, *under):
    pts = [q for q in pts if abs(q[0]) > .07 * q[2]]; sh = []
    for i in range(3): # three sheets deep, so that a heap looks like one
        p = pts[i::3]; sh += [sheet(U([at(env(k), x, y, 1, a) for x, y, k, a in p]), ('#f6ecd2', '#fffaf0', '#ecdfbf')[i]), sheet(U([at(flap(k), x, y, 1, a) for x, y, k, a in p]), '#b9a57c', r=0), sheet(U([at(disc(0, -.008 * k, .0125 * k), x, y, 1, a) for x, y, k, a in p]), '#c8432f')]
    fold(g, b, *under, *sh)
rl = np.random.RandomState(8)
air = [(x, y, .62, rl.uniform(-28, 28)) for x, y in ((-.78, .47), (-.70, .30), (-.86, .20), (.72, .50), (.84, .36), (.70, .24), (.88, .17))]; letters(air, .12, .13, sheet(U([box(x - .0035, 0, x + .0035, y) for x, y, *_ in air] + [box(-.92, 0, -.62, .02), box(.62, 0, .92, .02)]), '#a9792c'))
h = .125; coat = P((-.052, 0), (-.046, .115), (-.026, .150), (.026, .150), (.046, .115), (.052, 0)); keeper = at(coat, .36, .03, 1.05); face = disc(.36, .218, .029); cap = U([box(.328, .228, .392, .246), P((.334, .246), (.386, .246), (.394, .270), (.326, .270)), box(.312, .226, .345, .234)]); arm = LineString([(.335, .165), (.285, .135)]).buffer(.012); broom = U([LineString([(.312, .245), (.245, .055)]).buffer(.0045)]); brush = P((.262, .066), (.236, .075), (.196, .030), (.262, .028))
fold(.22, .12, sheet(broom, '#8a5a3c'), sheet(brush, '#d9a441'), sheet(keeper, '#23406a'), sheet(arm, '#1b3357'), sheet(face, '#b9c4c4'), sheet(cap, '#c8432f'), sheet(box(.18, 0, .52, .034), '#cbb78a'))
heap = [(x, .035 + rl.uniform(0, 1) * max(.012, .125 * math.exp(-((x + .42) / .27) ** 2) + .035 * math.exp(-((x - .74) / .12) ** 2)), .82, rl.uniform(-34, 34)) for x in np.r_[np.linspace(-.80, -.10, 34), rl.uniform(-.62, -.24, 16), np.linspace(.58, .86, 9)]]; rl.shuffle(heap)
letters(sorted(map(tuple, heap), key=lambda q: -q[1]), .38, .11, sheet(box(-.92, 0, .92, .032), '#8f7a4f'))

# ------------------------------------------------------------ four: the museum
spread(left='#c9d8c2', right='#c9d8c2')
def arch4(x, w, h): return U([box(x - w, 0, x + w, h - w), disc(x, h - w, w)])
hall = U([box(-.93, 0, .93, .62), P((-.93, .62), (0, .93), (.93, .62))]); bays = U([arch4(x, .085, .46) for x in (-.78, -.56, -.34, .34, .56, .78)] + [disc(-.0, .74, .0001)])
fold(-.54, -.15, sheet(hall.buffer(-.02), '#ffe9b8', .75), sheet(hall.difference(bays), '#6f9a86'), sheet(U([box(-.95, .595, .95, .635), LineString([(-.94, .625), (0, .935), (.94, .625)]).buffer(.014)]), '#f3ead2'))
cols = [U([box(x - .026, .03, x + .026, .52), box(x - .045, 0, x + .045, .035), box(x - .045, .50, x + .045, .54)]) for x in (-.86, -.60, .60, .86)]
fold(-.34, -.14, sheet(U(cols + [box(-.90, .54, .90, .585)]), '#f3ead2'))
# the kitchen, one wall left off, on its stage: Peg, the toaster, and the toast on its way up
room = box(-.36, .055, .36, .56); opening = box(-.345, .075, .345, .545); hung = [-.20, .435]
tiles = U([box(x, .30, x + .062, .335) for x in np.arange(-.335, .33, .070)]); shelf = U([box(.10, .425, .325, .435)] + [box(x, .435, x + w, .435 + h) for x, w, h in ((.125, .035, .05), (.172, .028, .034), (.212, .040, .058), (.268, .030, .040))])
cooker = U([box(-.335, .07, -.225, .225), box(-.340, .222, -.220, .234)]); kettle = U([disc(-.285, .262, .030), box(-.315, .232, -.255, .250), LineString([(-.258, .255), (-.232, .280)]).buffer(.006), LineString([(-.308, .285), (-.285, .312), (-.262, .285)]).buffer(.0045)]); door5 = box(-.318, .095, -.242, .185)
table = U([box(-.175, .195, .075, .210), box(-.160, .07, -.146, .2), box(.046, .07, .060, .2)]); toaster = U([box(-.110, .212, -.020, .262), disc(-.110 + .012, .256, .012), disc(-.020 - .012, .256, .012), box(-.024, .232, -.008, .240)])
slot = box(-.095, .262, -.035, .267); toast = U([at(U([box(-.020, 0, .020, .034), disc(-.011, .036, .012), disc(.011, .036, .012)]), x, y, 1, r) for x, y, r in ((-.085, .345, 14), (-.036, .375, -12))])
skirt = P((.128, .235), (.206, .235), (.232, .085), (.104, .085)); peg = U([P((.130, .23), (.128, .335), (.148, .358), (.188, .358), (.206, .335), (.204, .23)), LineString([(.136, .335), (.098, .300), (.082, .352)]).buffer(.011), LineString([(.200, .335), (.236, .306), (.246, .358)]).buffer(.011)])
face5 = U([disc(.160, .396, .031), disc(.129, .392, .007), disc(.081, .362, .011), disc(.247, .368, .011), box(.142, .07, .156, .09), box(.180, .07, .194, .09)]); hair = U([disc(.170, .405, .037), disc(.204, .432, .018)]); fringe = disc(.170, .405, .038).difference(U([box(.09, .30, .24, .410), disc(.150, .400, .012)])); apron = P((.136, .30), (.180, .30), (.186, .235), (.196, .115), (.118, .115), (.130, .235))
fold(-.10, .10, sheet(room.buffer(-.01), '#f0cf8e'), sheet(tiles, '#8fb8b0'), sheet(U([shelf, cooker]), '#4d7a8a'), sheet(U([kettle, door5]), '#c8432f'), sheet(U([box(hung[0] - .002, .47, hung[0] + .002, .55)]), '#5a4a3a'), sheet(P((-.255, .435), (-.145, .435), (-.180, .480), (-.220, .480)), '#fff0b0', 1), sheet(table, '#8a5a3c'), sheet(toaster, '#b9c4c4'), sheet(slot, '#3a3a3a', r=0), sheet(toast, '#b5702f'),
     sheet(hair, '#e6e2d8'), sheet(face5, '#c98f6a'), sheet(U([skirt, peg]), '#3f5f8f'), sheet(apron, '#fffaf0'), sheet(fringe, '#e6e2d8'), sheet(U([room.difference(opening), box(-.40, 0, .40, .06), box(-.38, .555, .38, .59)]), '#b88a3a'), glow=[-.20, .42, .08])
def tall(h): return U([ell(0, h * .42, h * .10, h * .42), ell(0, h * .93, h * .085, h * .07)] + [LineString([(0, h * .6), (s * h * .20, h * .45), (s * h * .16, h * .25)]).buffer(h * .014) for s in (-1, 1)])
def orb(h): return U([disc(0, h * .72, h * .2), LineString([(0, .5 * h), (0, 0)]).buffer(h * .012), ell(0, h * .72, h * .36, h * .055), box(-h * .1, 0, h * .1, h * .03)])
def many(h): return U([ell(0, h * .60, h * .20, h * .30)] + [LineString([(q * h * .05, h * .4), (q * h * .11, h * .18), (q * h * .09, 0)]).buffer(h * .013) for q in (-2, -1, 0, 1, 2)] + [LineString([(q * h * .05, h * .86), (q * h * .10, h * 1.02)]).buffer(h * .011) for q in (-1, 1)] + [disc(q * h * .10, h * 1.02, h * .028) for q in (-1, 1)])
def wing(h): return U([person(h), P((-.05 * h, .70 * h), (-.36 * h, .95 * h), (-.30 * h, .45 * h), (-.08 * h, .35 * h)), P((.05 * h, .70 * h), (.36 * h, .95 * h), (.30 * h, .45 * h), (.08 * h, .35 * h))])
A1 = [(orb(.30), -.50), (wing(.27), .56), (many(.34), .80)]; A2 = [(person(.20), -.70), (many(.24), -.46), (person(.13), -.27), (orb(.21), .33), (tall(.32), .54), (person(.17), .72), (wing(.21), .87)]
# Mr Lisle, who is thirty metres tall, sitting down so that the people behind can see
lisle = U([P((-.93, 0), (-.95, .30), (-.90, .42), (-.83, .43), (-.76, .35), (-.74, .16), (-.76, 0)), ell(-.815, .495, .058, .070), P((-.85, .02), (-.80, .16), (-.655, .285), (-.615, .255), (-.625, .03), (-.57, .0), (-.70, 0), (-.695, .15), (-.75, .02)), LineString([(-.86, .36), (-.77, .25), (-.655, .29)]).buffer(.022)])
fold(.12, .13, sheet(U([at(s, x, .0) for s, x in A1] + [lisle, box(-.95, 0, -.44, .012), box(.48, 0, .92, .012)]), '#2f5d62'), sheet(U([disc(-.50, .216, .022), disc(-.785, .507, .009), disc(.80, .215, .026)]), '#ffe9b8', .8))
# one pupil, aged nine, in sixty birds, going past on a loop of wire
rb = np.random.RandomState(9); loop = lambda t: ((1 - t) ** 2 * .93 + 2 * t * (1 - t) * .74 + t * t * .06, (1 - t) ** 2 * .06 + 2 * t * (1 - t) * .74 + t * t * .72)
wire = LineString([(.93, 0)] + [loop(t) for t in np.linspace(0, 1, 40)]).buffer(.0018); way = []; tries = 0
while len(way) < 60 and tries < 40000:
    tries += 1; t = rb.uniform(0, 1); x, y = loop(t); w = .035 + .055 * math.sin(t * math.pi); x += rb.uniform(-w, w); y += rb.uniform(-w, w)
    if .02 < x < .95 and y > .05 and all(math.hypot(x - p, (y - q) * 1.2) > .036 for p, q in way): way.append((x, y))
def bird(k): return U([ell(0, 0, .30 * k, .10 * k), P((-.06 * k, 0), (.16 * k, .02 * k), (.34 * k, .48 * k), (.10 * k, .30 * k)), P((-.10 * k, 0), (.08 * k, .0), (-.10 * k, .52 * k), (-.22 * k, .30 * k)), P((.24 * k, .02 * k), (.46 * k, .09 * k), (.44 * k, -.05 * k)), disc(-.30 * k, .05 * k, .085 * k)])
birds = [at(bird(rb.uniform(.042, .058)), x, y, 1, rb.uniform(-26, 14)) for x, y in way]; assert len(birds) == 60
fold(.24, .13, sheet(U([wire] + birds + [box(.80, 0, .94, .012)]), '#fbfaf5'))
fold(.36, .13, sheet(U([at(s, x, .0) for s, x in A2] + [box(-.90, 0, .92, .014)]), '#c4573f'), sheet(U([disc(.33, .151, .016), disc(-.46, .15, .020), disc(.54, .298, .008)]), '#fff0c8', .8))

# ------------------------------------------------------------ out
def poly(s):
    out = []
    for p in (s.geoms if hasattr(s, 'geoms') else [s]):
        if p.geom_type != 'Polygon' or p.area < 4e-6: continue
        p = p.simplify(.0006); ring = lambda c: [round(float(v) * 1e4) for q in list(c.coords)[:-1] for v in q]
        out.append([ring(p.exterior)] + [ring(h) for h in p.interiors])
    return out
half = {-1: box(-2, -1, 0, 3), 1: box(0, -1, 2, 3)}; crease = box(-.012, -1, .012, 3); data = []
for sp in SPREADS:
    folds = []
    for fo in sp['folds']:
        sh = []
        for i, s in enumerate(fo['sheets']):
            over = [q['s'] for q in fo['sheets'][i + 1:] if not q['e']]
            if s['e'] and over and s['s'].area > .05: s['s'] = s['s'].intersection(s['s'].difference(U(over)).buffer(.010)).difference(crease)    # card only behind the holes, and no light through the fold
            sh.append(dict(c=s['c'], e=s['e'], z=i, L=poly(s['s'].intersection(half[-1])), R=poly(s['s'].intersection(half[1]))))
        folds.append(dict(g=fo['g'], b=fo['b'], sheets=sh, **({'lamp': fo['lamp']} if 'lamp' in fo else {})))
    data.append(dict(left=sp['left'], right=sp['right'], folds=folds))
json.dump(data, open(sys.argv[1], 'w'), separators=(',', ':')); print(len(data), 'spreads', sum(len(f['sheets']) for s in data for f in s['folds']), 'sheets')
