"""8. Outside: the whole ship. One unit here is a hundred metres."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
r = Room('outside', ['sun', 'planet'], 57)
HL, RZ, RY, X0 = 200.0, 21.0, 17.0, -150.0          # half length, half height, half depth, where the boat hall is
def sz(x): t = max(-.99999, min(.99999, x / HL)); return (1 - t ** 2.6) ** .62 if t > 0 else (1 - abs(t) ** 7) ** .5
def hull(x, a, out=0):          # a = 0 faces the viewer (-y), pi/2 is up
    s = sz(x); c, q = cos(a), sin(a); k = 2 / 2.7; y = -math.copysign(abs(c) ** k, c) * RY * s; z = math.copysign(abs(q) ** k, q) * RZ * s * (1 if q > 0 else 1.12)
    if out: n = Vector((0, y / (RY * RY) if RY else 0, z / (RZ * RZ))); n.normalize(); y += n.y * out; z += n.z * out
    return Vector((x, y, z))
def frame(x, a):
    p = hull(x, a); tx = (hull(x + .5, a) - hull(x - .5, a)).normalized(); ta = (hull(x, a + .01) - hull(x, a - .01)).normalized(); n = ta.cross(tx).normalized()
    if n.dot(Vector((0, p.y, p.z))) < 0: n = -n
    ta = n.cross(tx).normalized(); ta = ta if ta.z * cos(a) >= 0 or abs(cos(a)) < .1 else -ta; return Matrix(((tx.x, ta.x, n.x, p.x), (tx.y, ta.y, n.y, p.y), (tx.z, ta.z, n.z, p.z), (0, 0, 0, 1)))
PL = ['#8d8f8e', '#7e8180', '#9a9a94', '#6f7374', '#a39d90', '#87827a']
with r.to('V'):
    r.grid(lambda u, v: hull(-HL + 2 * HL * u, 2 * pi * v), 260, 72, 'paintmetal', '#6a6d6e', uv=lambda u, v: (400 * u, 120 * v), closed_v=True, solid=True)
    # great ribs, every ten units, and long strakes
    for i in range(-19, 20):
        x = i * 10.0 + R.uniform(-1, 1); w = .35
        if abs(x) > 195: continue
        r.sweep([(-w, -.2), (w, -.2), (w * .8, .55), (-w * .8, .55)], [hull(x, 2 * pi * k / 72) for k in range(72)], 'paintmetal', '#85847e', closed=True, side=lambda i: (1, 0, 0))
    for a in (-.9, -.35, .28, .62, .95, 1.35):
        r.sweep([(-.16, -.1), (.16, -.1), (.16, .32), (-.16, .32)], [hull(-192 + 380 * k / 150, a) for k in range(151)], 'paintmetal', '#7b7b76', side=lambda i, a=a: tuple(frame(-192 + 380 * i / 150, a).col[1][:3]))
# plating and machinery, three sizes, thick round the boat hall
v, f, C = {}, {}, None
def block(x, a, sx, sy, h, col, taper=1.0, mat='paintmetal'):
    m = frame(x, a); L = v.setdefault((mat, col), []); F = f.setdefault((mat, col), []); n = len(L); X, Y = sx / 2, sy / 2
    for px, py, pz in ((-X, -Y, -.05), (X, -Y, -.05), (X, Y, -.05), (-X, Y, -.05), (-X * taper, -Y * taper, h), (X * taper, -Y * taper, h), (X * taper, Y * taper, h), (-X * taper, Y * taper, h)): L.append(tuple(m @ Vector((px, py, pz))))
    F.extend([(n + 4, n + 5, n + 6, n + 7), (n, n + 1, n + 5, n + 4), (n + 1, n + 2, n + 6, n + 5), (n + 2, n + 3, n + 7, n + 6), (n + 3, n, n + 4, n + 7)]); return m
wv, wf, wu, wc = [], [], [], []
def windows(m, sx, sy, h, rows):
    """bands of windows standing a hair off a block; uv counts windows (4 m apart, decks 4 m apart)"""
    for k in range(rows):
        y = -sy / 2 + sy * (k + .5) / rows; L = sx * R.uniform(.55, .96); hh = min(.045, sy / rows * .5); n = len(wv); o = R.randrange(4000); [wv.append(tuple(m @ Vector(p))) for p in ((-L / 2, y - hh / 2, h + .004), (L / 2, y - hh / 2, h + .004), (L / 2, y + hh / 2, h + .004), (-L / 2, y + hh / 2, h + .004))]; wf.append((n, n + 1, n + 2, n + 3)); N = L / .04; wu.extend([(o, k * 7 + o % 13), (o + N, k * 7 + o % 13), (o + N, k * 7 + o % 13 + 1), (o, k * 7 + o % 13 + 1)])
NAMED = lambda x, a: X0 + 8.5 < x < X0 + 54 and abs(a - .30) < .15
def rx(): return R.uniform(-196, 198)
for i in range(5200):         # plates
    x, a = rx(), R.uniform(-1.5, 2.2); sx, sy = R.uniform(1.2, 5.5), R.uniform(.5, 2.2); sx *= .5 if NAMED(x, a) else 1; h = R.uniform(.03, .22); m = block(x, a, sx, sy, h, R.choice(PL), .98)
    if R.random() < .42 and -.8 < a < 1.7: windows(m, sx, sy, h, R.choice((1, 1, 2, 3)))
for i in range(9000):         # machinery
    x, a = rx(), R.uniform(-1.5, 2.2); s = R.uniform(.12, .7) * (.25 if NAMED(x, a) else 1); h = s * R.uniform(.2, 1.1); m = block(x, a, s * R.uniform(.5, 2.4), s, h, R.choice(PL), R.uniform(.7, 1))
    if R.random() < .2: windows(m, s, s, h, 1)
for i in range(15000):        # fine work near the boat hall
    x = X0 + R.gauss(0, 7.5); a = R.gauss(.05, .38); p = hull(x, a); h0 = hull(X0, 0)
    if hypot(p.x - h0.x, p.z - h0.z) < .72: continue
    s = abs(R.gauss(0, .10)) + .03; h = s * R.uniform(.08, .5); m = block(x, a, s * R.uniform(.6, 3.2), s, h, R.choice(PL), R.uniform(.85, 1))
    if R.random() < .16 and s > .08: windows(m, s * 1.4, s, h, 1)
# the town on her back: towers and glasshouses along the spine
for i in range(1500):
    x = R.uniform(-165, 150); d = abs(R.gauss(0, 1)); y = R.gauss(0, 5.0); a = pi / 2 + y / 22; tall = max(.4, R.expovariate(.42) * math.exp(-(y / 6) ** 2) * (1.6 if -130 < x < 40 else .8)); tall = min(tall, 11); w = R.uniform(.5, 1.6) * (.7 + tall * .05); dims = [w * R.uniform(.6, 1.6)]; m = block(x, a, w, dims[0], tall, R.choice(PL), 1)
    D_ = dims[-1]
    for sd, (wid, dep) in enumerate(((w, D_), (D_, w), (w, D_), (D_, w))):       # windows up the sides
        if R.random() < .85: q = m @ Rot(sd * pi / 2) @ T(0, -dep / 2 - .004, tall / 2) @ Rot(pi / 2, 'X'); windows(q, wid * .9, tall * .92, .004, max(1, min(14, int(tall / R.choice((.2, .3, .45))))))
for (mat, col), L in v.items():
    with r.to('V'): r.mesh(L, f[mat, col], mat, col)
r.mesh(wv, wf, 'glaze', '#ffcf94', uv=wu, light='win')
def glasshouse(x, L, w, h):
    m = frame(x, pi / 2)
    with r.at(m), r.to('V'): r.grid(lambda u, v: ((u - .5) * L, w * cos(pi * v), h * sin(pi * v) - .1), 40, 12, 'glaze', '#46565c', smooth=False); [r.tube([(-L / 2 + L * k / 40, w * 1.01 * cos(pi * q / 12), h * 1.01 * sin(pi * q / 12) - .1) for q in range(13)], .035, 'paintmetal', '#dfe6dc', n=4, caps=False) for k in range(41)]
    with r.at(m): r.grid(lambda u, v: ((u - .5) * L * .98, w * 1.004 * cos(pi * (.12 + .76 * v)), h * 1.004 * sin(pi * (.12 + .76 * v)) - .1), 40, 6, 'glaze', '#ffd08a', uv=lambda u, v: (u * L * 6, v * 9), light='glass')
glasshouse(-58, 26, 1.6, 2.0); glasshouse(-28, 14, 1.2, 1.4); glasshouse(74, 18, 1.5, 1.8)
# engines aft, dead
for a in range(7):
    b = a * 2 * pi / 6; q = 0 if a == 6 else 9.5
    with r.at(T(-193, q * cos(b), q * sin(b)), Rot(-pi / 2, 'Y')), r.to('V'): r.lathe([(2.2, -2), (3.0, 1), (3.5, 4), (3.9, 9), (3.7, 9), (3.2, 4), (1.6, 1), (0, 1)], 'soot', '#a09a90', n=40)
# her name, three hundred metres high
nm = frame(X0 + 26, .30); p0 = hull(X0 + 26, .30)
for ch, k in zip('NO TROUBLE AT ALL', range(17)):
    if ch != ' ':
        x = X0 + 11 + k * 2.55; m = frame(x, .30)
        with r.at(m, Rot(-pi / 2, 'X') if 0 else Matrix(((1, 0, 0, 0), (0, 0, 1, -1.5), (0, -1, 0, .75), (0, 0, 0, 1)))), r.to('V'): r.text(ch, 4.2, 'paintmetal', '#d8d2c2' if k != 16 else '#efece4', .75)
# the boat hall's front: a round window over a door, in a stone facing let into the plating
m = frame(X0, 0)
with r.at(m, Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))):       # x along the ship, z up, -y out
    circ = lambda q, cz=.10, n=56: [(q * cos(6.283 * k / n), cz + q * sin(6.283 * k / n)) for k in range(n)]; door = [(-.16, -.30), (.16, -.30), (.16, -.12), (-.16, -.12)]
    with r.to('A', 9):
        r.plate([(-.62, -.55), (.62, -.55), (.62, .46), (.40, .62), (-.40, .62), (-.62, .46)], [circ(.125), door], .10, 'limestone', '#d8ccb8', .004); 
        with r.at(T(0, -.10, 0)): pass
        for q, w in ((.135, .014), (.175, .008)): r.sweep([(-w, -.012), (w, -.012), (w, .012), (-w, .012)], [(x, -.004, z) for x, z in circ(q)], 'brass', closed=True, side=lambda i: (0, 1, 0))
        for k in range(24): a = 6.283 * k / 24; r.box((.21 * cos(a), -.004, .10 + .21 * sin(a)), (.012, .012, .012), 'brass', bevel=.002)
        r.box((0, -.03, -.31), (.52, .10, .02), 'limestone', '#e6dccb', .003); [r.box((s * .185, -.012, -.21), (.03, .03, .20), 'limestone', '#e6dccb', .004) for s in (-1, 1)]; r.box((0, -.012, -.105), (.42, .03, .03), 'limestone', '#e6dccb', .004)
        for s in (-1, 1): [r.box((s * (.30 + .09 * k), -.012, .02), (.022, .04, .98 - .12 * k), 'limestone', '#cfc3ae', .004) for k in range(4)]
        r.box((0, .20, -.21), (.34, .02, .20), 'soot', bevel=0)
    r.plate(circ(.125), [], .01, 'glaze', '#ffd9a0', light='rose')
    with r.to('V'): [r.box((q, .0, .10), (.004, .006, 2 * sqrt(.125 ** 2 - q * q)), 'brass', bevel=0) for q in (-.08, -.04, 0, .04, .08)]; [r.box((0, .0, .10 + q), (2 * sqrt(.125 ** 2 - q * q), .006, .004), 'brass', bevel=0) for q in (-.08, -.04, 0, .04, .08)]
    r.box((0, .185, -.21), (.32, .004, .17), 'glaze', '#ffc890', bevel=0, light='rose')
# the bridge window, far forward: a single bright line
m = frame(188, .25)
with r.at(m): r.mesh([(-.5, -.03, .06), (.5, -.03, .06), (.5, .03, .06), (-.5, .03, .06)], [(0, 1, 2, 3)], 'glaze', '#a8c8ff', light='bridge')
sd = Vector((.86, .30, -.40)).normalized(); r.light('SUN', 'sun', (0, 0, 60), 5, '#fff0dc', aim=tuple(Vector((0, 0, 60)) + sd), angle=.01)
r.light('AREA', 'planet', (0, 120, -190), 9.0e6, '#7fb0ff', 420, aim=(0, 0, 0)); r.light('AREA', 'planet', (-60, -200, -120), 9.0e5, '#5f88d0', 260, aim=(-60, 0, 0))
r.glows('win', 'planet', 0, 5); r.glows('glass', 'planet', 0, 1.6); r.glows('rose', 'planet', 0, 5); r.glows('bridge', 'planet', 0, 6)
r.probe((X0, -30, 0), (-210, -60, -40), (210, 40, 60)); r.meta.update(cell=20, sun=list(sd), hall=list(hull(X0, 0)), unit=100, path=[[0, 0, 0, 1], [1, 0, 0, 1]])
h = hull(X0, 0)
if __name__ == '__main__': r.main(dict(
    a=dict(pos=(X0 - 25, h.y - 60, 6), aim=(X0 + 60, 0, 4), fov=60), b=dict(pos=(X0 - .4, h.y - 1.3, .1), aim=(X0 + .1, h.y, .05), fov=65), c=dict(pos=(X0 - 3, h.y - 7, -.5), aim=(X0 + 16, h.y, 4), fov=70), d=dict(pos=(-60, -160, 60), aim=(0, 0, 0), fov=80),
    e=dict(pos=(-120, -28, 34), aim=(-20, 0, 18), fov=60), f=dict(pos=(230, -60, 10), aim=(120, 0, 0), fov=60)), 2048, 256)
