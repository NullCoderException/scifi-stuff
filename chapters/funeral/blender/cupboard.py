"""7. A cupboard."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from props import lantern
r = Room('cupboard', ['fill', 'spill'], 41)
W, D, HT = 2.0, 1.5, 2.45; WALL = '#cfd0bd'; DADO = '#7f8f7c'
with r.to('A', 1):
    # the corridor it opens off, y < 0
    r.box((0, -1.62, -.05), (7, 3.0, .1), 'terrazzo', '#d8d4c8', 0); r.box((0, -1.62, HT + .15), (7, 3.0, .1), 'plaster', '#c8c4b4', 0); r.box((0, -1.50 - .05 - .1, 1.2), (7, .1, 2.6), 'plaster', WALL, 0) if 0 else r.box((0, -1.55, 1.2), (7, .1, 2.6), 'plaster', WALL, 0)
    r.plate([(-3.5, 0), (3.5, 0), (3.5, 2.6), (-3.5, 2.6)], [[(-.42, -.02), (.42, -.02), (.42, 2.05), (-.42, 2.05)]], .10, 'plaster', WALL)
    r.box((-3.55, -.8, 1.2), (.1, 1.6, 2.6), 'plaster', WALL, 0)
    for x0, x1 in ((-3.5, -.50), (.50, 3.5)): r.box(((x0 + x1) / 2, -.012, .06), (x1 - x0, .025, .12), 'walnut', '#a87c5c', .006)
    r.box((0, -1.49, .06), (7, .025, .12), 'walnut', '#a87c5c', .006)
    # inside
    r.box((0, .1 + D / 2, -.04), (W, D, .08), 'oak', '#a08868', 0); r.box((0, .1 + D / 2, HT + .05), (W, D, .1), 'plaster', '#d8d4c4', 0)
    for s in (-1, 1): r.box((s * (W / 2 + .05), .1 + D / 2, HT / 2), (.1, D, HT), 'brick', '#d8d8c8', 0)
    r.box((0, .1 + D + .05, HT / 2), (W + .2, .1, HT), 'brick', '#d8d8c8', 0)
with r.to('A', 1.5):
    for s in (-1, 1): r.box((s * .46, .05, 1.03), (.08, .14, 2.10), 'walnut', '#d8b08c', .006); 
    r.box((0, .05, 2.09), (1.0, .14, .09), 'walnut', '#d8b08c', .006)
    with r.at(T(-.42, -.02, 0), Rot(radians(-168))): r.box((.42, .02, 1.02), (.83, .035, 2.03), 'paintmetal', '#7d8c78', .006); [r.box((.42, -.004, z), (.60, .012, h), 'paintmetal', '#8a9984', .008) for z, h in ((.52, .72), (1.44, .86))]; r.lathe([(0, 0)], 'brass') if 0 else r.box((.77, -.02, 1.02), (.03, .05, .12), 'brass', bevel=.01)
YB = .1 + D
# ---- the lamp shelf along the back
with r.to('B', 2):
    r.box((.0, YB - .14, 1.62), (1.98, .26, .024), 'oak', '#cdb48e', .004, grain='long'); [r.box((x, YB - .10, 1.53), (.03, .18, .15), 'oak', '#b89a70', .004) for x in (-.8, 0, .8)]
    r.box((-.15, YB - .13, 2.06), (1.66, .24, .024), 'oak', '#cdb48e', .004, grain='long'); [r.box((x, YB - .10, 1.98), (.03, .16, .13), 'oak', '#b89a70', .004) for x in (-.85, .5)]
LX = [-.90 + i * .162 for i in range(12)]; GAP = 7
with r.record() as L, r.to('B', 2): lantern(r, False, '#4a5e56', 20)
r.parts = r.parts[:-len(L.parts)]
for i, x in enumerate(LX):
    if i != GAP: r.again(L.parts, T(x + R.uniform(-.004, .004), YB - .14, 1.632), Rot(pi / 2 + R.uniform(-.2, .2)))
with r.to('V'):         # dust on the shelf, a clean ring where the twelfth stood
    n = 48; x, y = LX[GAP], YB - .14; v = [(x + .073 * cos(6.283 * k / n), y + .073 * sin(6.283 * k / n), 1.6326) for k in range(n)] + [(x + .10 * max(-.8, min(.8, 1.4 * cos(6.283 * k / n))), y + .125 * max(-1, min(1, 1.4 * sin(6.283 * k / n))), 1.6326) for k in range(n)]
    r.mesh(v, [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)], 'plaster', '#8f897c')
# ---- top shelf: paint, soap, bulbs
with r.to('B', 3):
    def tin(x, rad, h, col, label, drip=None):
        with r.at(T(x, YB - .14, 2.072)):
            r.lathe([(0, 0), (rad, 0), (rad + .003, .004), (rad, .008), (rad, h - .008), (rad + .004, h - .004), (rad, h), (rad - .010, h - .003), (rad - .012, h - .008), (0, h - .008)], 'paintmetal', '#b8bab4', n=26); r.lathe([(rad + .0012, h * .16), (rad + .0012, h * .80)], 'paper', '#f0e8d4', n=26, a0=pi * 1.12, a1=pi * 1.88, solid=False)
            r.lathe([(rad + .0016, h * .80), (rad + .0018, h * .985)], 'glaze', col, n=26, solid=False)
            for j, w in enumerate(label.split('|')):
                with r.at(T(0, -rad - .0024, h * .62 - j * .020)): r.text(w, .0155, 'soot', '#20201c', .0004)
            r.tube([((rad + .002) * cos(a), (rad + .002) * sin(a) * .2 - rad * .0, h * .9 + .06 * sin(a) * (1 if 0 else -1)) for a in [pi + pi * k / 12 for k in range(13)]], .0012, 'soot', '#a0a0a0', n=4) if 0 else None
    tin(-.78, .062, .125, '#3f7a4c', "ROW 61|DOOR"); tin(-.62, .062, .125, '#4c8a50', "ROW 61|FRAME"); tin(-.45, .050, .10, '#d8c89a', "BRANDT|SIDE"); tin(-.32, .050, .10, '#6a4a34', "OKAFOR|SIDE"); tin(-.14, .062, .125, '#e8e4d8', "WHITEWASH")
    for k in range(3): r.box((.08 + .003 * k, YB - .14, 2.072 + .028 + .056 * k), (.12, .08, .052), 'paper', ('#e6d9a8', '#dccf9c', '#e6d9a8')[k], .003, rot=.1 * (k - 1))
    with r.at(T(.081, YB - .183, 2.085)): r.text('SOAP', .022, 'soot', '#6a2a1a', .0004)
    r.box((.34, YB - .13, 2.13), (.22, .16, .115), 'paper', '#c8a878', .002)
    with r.at(T(.34, YB - .2108, 2.115)): r.text('FUSES (GOOD)', .021, 'soot', '#20201c', .0004)
# ---- the isolator: grey iron, a red handle, a cable as thick as a wrist
IX, IZ = -.38, 1.12
with r.at(T(IX, YB - .002, IZ)), r.to('B', 3):
    r.box((0, -.07, 0), (.34, .14, .46), 'paintmetal', '#8b9296', .016, seg=3); r.box((0, -.145, -.005), (.30, .02, .40), 'paintmetal', '#979ea2', .008); [r.box((x, -.156, z), (.018, .012, .018), 'soot', bevel=.003) for x in (-.13, .13) for z in (-.18, .17)]
    with r.at(T(0, -.1555, -.125)): r.text('MAIN ISOLATOR', .030, 'glaze', '#f2efe4', .0008)
    with r.at(T(0, -.1555, -.160)): r.text('HAND OPERATION ONLY', .0195, 'glaze', '#f2efe4', .0008)
    for a, tx in ((radians(140), 'ON'), (radians(40), 'OFF')):
        with r.at(T(.112 * cos(a), -.1555, .035 + .112 * sin(a) - .008)): r.text(tx, .024, 'glaze', '#f2efe4', .0008)
    with r.at(T(0, -.155, .035), Rot(pi / 2, 'X')): r.lathe([(0, 0), (.062, 0), (.060, .008), (.03, .012), (0, .012)], 'paintmetal', '#7b8286', n=28)
    r.tube([(0, -.075, -.23), (0, -.075, -.45), (.0, -.075, -1.14)], .036, 'soot', '#5a5650', n=18)
    for z in (-.42, -.92): r.box((.01, -.05, z), (.12, .10, .03), 'paintmetal', '#7b8286', .005)
with r.at(T(IX, YB - .002, IZ), T(0, -.168, .035), Rot(radians(50), 'Y') if 0 else Rot(0)), r.part('handle'):      # points along the bar; the web turns it from ON to OFF
    with r.at(Rot(pi / 2, 'X')): r.lathe([(0, 0), (.030, 0), (.030, .022), (.022, .030), (0, .030)], 'paintmetal', '#c02a1c', n=22)
    r.box((0, -.022, .045), (.030, .020, .15), 'paintmetal', '#c02a1c', .008); r.tube([(0, -.024, .115), (0, -.075, .115)], .013, 'paintmetal', '#c02a1c', n=14)
# ---- the docket on its nail beside the door (inside, on the left wall)
DOCK = ["R. MARROW, ELECTRICAL.  QUAY ST, MOORING.", "JOB 2207.  CLIENT: THE SHIP.", "", "TO FIT SIX ISOLATORS AT CLIENT'S OWN LOCATIONS:", "BOAT HALL, DYER'S ROW, ORCHARD, CISTERN,", "STACKS, BRIDGE. CLIENT SUPPLIED THE FITTINGS.", "NONE OF THE SIX IS ON THE DRAWINGS.", "", "ADVISED CLIENT THE CUPBOARD ISOLATOR DOES THE", "WHOLE JOB IN ONE GO. FOUR MINUTES, NO WALKING.", "", "CLIENT SAYS THAT IS TOO MUCH TO ASK OF ONE", "PERSON, TO DO TO SOMEONE THEY KNOW. WANTS IT IN", "SIX PARTS FIRST, SO THERE IS LESS OF CLIENT BY", "THE CUPBOARD.", "", "HAVE SAID THIS IS NOT WHAT ISOLATORS ARE FOR.", "", "44 MARKS.                      SECOND NOTICE."]
with r.at(T(-W / 2 + .004, .82, 1.44), Rot(pi / 2)), r.to('B', 5):       # faces +x
    w, h = .235, .33; r.grid(lambda u, v: ((u - .5) * w, -.004 - .016 * (1 - v) ** 2 - .004 * sin(u * 3), (v - .5) * h), 10, 14, 'paper', '#f2e2b4', flip=False); r.grid(lambda u, v: ((u - .5) * w, -.003 - .016 * (1 - v) ** 2 - .004 * sin(u * 3), (v - .5) * h), 10, 14, 'paper', '#e8d8b0', flip=True)
    for k, l in enumerate(DOCK):
        z = h / 2 - .036 - k * .0148; v = z / h + .5
        if l:
            with r.at(T(-w / 2 + .014, -.0066 - .016 * (1 - v) ** 2 - .004 * sin(.5 * 3), z)): r.text(l, .0077 if k else .0088, 'soot', '#2a3050', .0002, align='LEFT')
    r.tube([(0, .01, h / 2 - .014), (0, -.022, h / 2 - .010)], .0016, 'soot', '#b0b0b0', n=6); r.lathe([(0, 0)], 'soot') if 0 else r.box((0, -.023, h / 2 - .0098), (.007, .002, .007), 'soot', '#b0b0b0', .0006)
# ---- the coat: a child's blue duffel on a hook on the right wall
def cloth(fn, nu, nv, tint, **k): r.grid(fn, nu, nv, 'cloth', tint, **k)
HX, HY, HZ = W / 2 - .02, .78, 1.56
with r.at(T(HX, HY, HZ), Rot(-pi / 2)), r.to('B', 3):      # faces -x; local x runs along the wall
    r.box((0, 0, .06), (.05, .02, .10), 'brass', bevel=.004); r.tube([(0, -.01, .05), (0, -.05, .045), (0, -.075, .06), (0, -.075, .085)], .006, 'brass', n=10)
with r.at(T(HX, HY, HZ), Rot(-pi / 2)), r.part('coat', (0, 0, 0)):
    BL = '#3a68b4'; H_ = .70; fold = lambda a, t: (.010 + .020 * t) * sin(5 * a + 1.3) + (.006 + .012 * t) * sin(9 * a + 2.1 + 2 * t)
    def body(u, v):
        t = 1 - v; a = 2 * pi * u; w = .045 + .135 * min(1, t / .13) ** .55 + .055 * t; d = .035 + .035 * min(1, t / .2) + .02 * t; f = fold(a, t); z = .01 - H_ * t - .012 * (abs(cos(a)) ** 2) * (t > .02) * min(1, t * 8)
        return (cos(a) * (w + f), -.085 - .01 * t + sin(a) * (d + f * .6), z)
    cloth(body, 72, 40, BL, closed_u=True); cloth(lambda u, v: (lambda p: (p[0] * .94, (p[1] + .09) * .88 - .09, p[2] + .002))(body(u, v * .3)), 48, 6, '#7a2f2a', closed_u=True, flip=True)
    for s in (-1, 1):       # sleeves
        def slv(u, v, s=s):
            t = 1 - v; a = 2 * pi * u; c = (s * (.150 + .055 * t + .02 * sin(pi * t)), -.085 - .035 * t, -.075 - .47 * t); q = .058 - .010 * t; f = .005 * sin(4 * a + 6 * t) + .004 * sin(t * 26 + a); return (c[0] + (q + f) * cos(a), c[1] + (q + f) * sin(a), c[2] + .02 * s * cos(a) * s)
        cloth(slv, 26, 26, BL, closed_u=True); cloth(lambda u, v, s=s: (lambda p: p)(slv(u, .0 + v * .06, s)), 26, 1, '#2a4a7c', closed_u=True, flip=True)
        r.tube([Vector(slv(k / 20, .07, s)) for k in range(20)], .004, 'cloth', '#2a4a7c', closed=True, n=5)
    def hood(u, v): a = 2 * pi * u; t = v; return (cos(a) * (.075 + .055 * sin(pi * t) - .03 * t), -.095 + sin(a) * (.040 + .030 * sin(pi * t)) - .02 * t, -.02 - .17 * t + .012 * cos(2 * a))
    with r.at(T(0, -.035, .02), Rot(-.18, 'X')): cloth(hood, 32, 14, '#4070bc', closed_u=True, flip=True); cloth(lambda u, v: (lambda p: (p[0] * .9, (p[1] + .1) * .86 - .1, p[2] + .004))(hood(u, v)), 32, 10, '#7a2f2a', closed_u=True)
    r.tube([(0, -.105, .02), (0, -.09, .055), (0, -.075, .07), (0, -.06, .05)], .003, 'cloth', '#24406c', n=6)
    fy = lambda z: body(.75, 1 + (z - .01) / H_)[1]
    r.grid(lambda u, v: ((u - .5) * .050 + .010, fy(-.13 - .52 * (1 - v)) - .006, -.13 - .52 * (1 - v)), 3, 16, 'cloth', '#4474c0')
    for k in range(4):
        z = -.19 - k * .115; y = fy(z) - .014; r.tube([(-.030, y, z - .006), (-.012, y - .004, z), (.012, y - .004, z), (.030, y, z + .006)], lambda t: .0045 + .0035 * sin(pi * t), 'walnut', '#e8c08c', n=8)
        for s in (-1, 1): r.tube([(s * .062, y + .006, z + .008), (s * .02, y, z + .003), (s * .062, y + .006, z - .008)], .0018, 'cloth', '#e0d0a8', n=5); r.box((s * .070, y + .008, z), (.024, .005, .032), 'cloth', '#6a4a30', .002)
    for s in (-1, 1): r.box((s * .115, fy(-.47) + .010, -.50), (.105, .012, .115), 'cloth', '#4070bc', .005); r.box((s * .115, fy(-.47) + .006, -.445), (.112, .014, .038), 'cloth', '#4474c0', .005)
    with r.at(T(.030, fy(-.19) - .034, -.20), Rot(.10, 'Y')):       # the luggage label
        r.tube([(0, .006, .012), (.012, 0, -.012), (.018, 0, -.03)], .0008, 'cloth', '#e8dcc0', n=4); r.plate([(-.018, -.115), (.054, -.115), (.054, -.045), (.040, -.030), (-.004, -.030), (-.018, -.045)], [], .0012, 'paper', '#e8cf9c')
        for j, w in enumerate(('H.', 'Found 1073,', 'Row School,', 'behind radiator.', 'Keep for', 'collection.')):
            with r.at(T(.018, -.0006, -.050 - j * .0112)): r.text(w, .0092, 'soot', '#1a2238', .0002)
# ---- bucket, mop, brooms
with r.at(T(.62, YB - .30, 0)), r.to('B', 3):
    r.lathe([(0, .004), (.112, .004), (.116, 0), (.148, .27), (.154, .275), (.150, .28), (.144, .272), (.114, .014), (0, .012)], 'paintmetal', '#a8aeae', n=36); r.lathe([(0, .10), (.120, .10)], 'glaze', '#4a4c44', n=30, solid=False, smooth=False); [r.tube([(rr * cos(a), rr * sin(a), z) for a in [6.283 * k / 36 for k in range(36)]], .003, 'paintmetal', '#a8aeae', closed=True, n=6) for rr, z in ((.128, .09), (.141, .20))]
    r.tube([(.150 * cos(a), .05 * sin(a) * .4 - .02, .262 - .15 * sin(a) * .2) for a in [pi * k / 16 + pi for k in range(17)]], .003, 'soot', '#a0a0a0', n=5)
with r.at(T(.62, YB - .30, 0)), r.part('mop', (0, 0, .1)):
    r.tube([(-.03, -.02, .10), (.05, .13, .80), (.12, .25, 1.42)], .0125, 'oak', '#e0c498', n=10)
    for k in range(46): a = 6.283 * k / 46 + R.uniform(-.1, .1); q = R.uniform(.03, .10); r.tube([(-.026 + .02 * cos(a), -.01 + .02 * sin(a), .16), (-.03 + q * .7 * cos(a), -.02 + q * .7 * sin(a), .125), (-.03 + q * cos(a), -.02 + q * sin(a), .085)], .0052, 'cloth', R.choice(['#b8b4a4', '#a8a494', '#c8c4b4']), n=5, caps=False)
    r.lathe([(0, .135), (.03, .14), (.034, .165), (.018, .19), (0, .19)], 'paintmetal', '#a8aeae', n=16) if 0 else r.box((-.024, -.010, .165), (.10, .03, .05), 'paintmetal', '#a8aeae', .01)
def broom(x, y, lean, col, h=1.36):
    with r.at(T(x, y, 0), Rot(lean, 'Y'), Rot(-.10, 'X')):
        r.tube([(0, 0, .13), (0, 0, h)], .012, 'oak', '#d8b888', n=10); r.box((0, 0, .125), (.30, .055, .04), 'oak', '#c09a68', .01)
        for k in range(180): bx, by = R.uniform(-.14, .14), R.uniform(-.02, .02); r.tube([(bx, by, .11), (bx * 1.10 + R.uniform(-.006, .006), by * 1.6 + R.uniform(-.006, .006), .0)], .0018, 'cloth', col, n=3, caps=False)
with r.to('V'): broom(.80, YB - .10, .10, '#c89a50'); broom(.36, YB - .09, -.05, '#4a3a30', 1.28)
# ---- light: a little blue down the corridor from the bridge window; and a soft fill that follows the visitor's lamp
r.light('AREA', 'spill', (3.4, -.8, 1.4), 9, '#9cc0ff', 1.0, aim=(-1, -.7, 1.0), size_y=1.8)
r.light('POINT', 'fill', (.08, .62, 1.25), 10, kelvin(2900), .12); r.light('POINT', 'fill', (.3, -.75, 1.25), 6, kelvin(2900), .12)
r.probe((0, .75, 1.3), (-W / 2, .1, 0), (W / 2, YB, HT)); r.probe((0, -.75, 1.3), (-3.5, -1.5, 0), (3.5, 0, 2.55))
r.meta.update(cell=.8, path=[[3.0, -.75, 0, .35], [.0, -.75, 0, .35], [0, .1, 0, .18], [-.05, .72, 0, .34]], gap=[LX[GAP], YB - .14, 1.632])
if __name__ == '__main__': r.main(dict(
    a=dict(pos=(.15, -.75, 1.45), aim=(-.02, 1.4, 1.2), fov=75), b=dict(pos=(-.15, .5, 1.45), aim=(1, .8, 1.25), fov=60), c=dict(pos=(-.38, .75, 1.45), aim=(-1, .82, 1.44), fov=48), d=dict(pos=(-.2, .55, 1.45), aim=(-.3, 1.6, 1.3), fov=70),
    e=dict(pos=(.1, .4, 1.5), aim=(.6, 1.5, .5), fov=65), f=dict(pos=(-.1, .7, 1.7), aim=(-.4, 1.6, 2.1), fov=60)), 2048, 512)
