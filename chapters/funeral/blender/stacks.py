"""5. The stacks: a shaft lined with lit brass pigeonholes, and a bridge across it."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
r = Room('stacks', ['cells', 'night'], 23)
C, RAD = 16.0, 16.0; NA = 240; CH = .28; Z0, Z1 = -4.2, 5.6; ROWS = round((Z1 - Z0) / CH); DEEP, TOP = -300.0, 84.0
IRON, BR = '#5c5852', '#ffffff'; P = lambda a, q, z: (q * sin(a), C - q * cos(a), z)      # a = 0 is the way in, pi the way out
gate = lambda a, w=1.75: min(abs(math.remainder(a, 2 * pi)), abs(math.remainder(a - pi, 2 * pi))) < w / RAD
AMB = ['#ffb25a', '#ffa648', '#ffbf6e', '#ff9c3c', '#ffc67c']; dA = 2 * pi / NA
# ---- cells near enough to look into: brass bars in front, a glowing box behind
v, f, t = [], [], []; BINS = {}
def quad(key, a, b, c, d): L = BINS.setdefault(key, ([], [])); n = len(L[0]); L[0].extend((a, b, c, d)); L[1].append((n, n + 1, n + 2, n + 3))
for j in range(ROWS):
    z = Z0 + j * CH
    for i in range(NA):
        a = i * dA; am = a + dA / 2; doorway = gate(am) and -.4 < z < 3.55
        if doorway: continue
        a0, a1, z0, z1 = a + .0012, a + dA - .0012, z + .02, z + CH - .02; q0, q1 = RAD + .035, RAD + .33; k = R.random(); dead = k < .06; c = R.choice(AMB); lv = 0 if dead else R.choice((.12, .25, .45, .7, 1, 1.7))
        p = lambda A, Q, Z: P(A, Q, Z)
        if dead: quad(('w', '#2a2018'), p(a0, q1, z0), p(a1, q1, z0), p(a1, q1, z1), p(a0, q1, z1)); continue
        key = lambda g, s: (g, c, round(lv * s, 2))
        quad(key('in', .34), p(a0, q1, z0), p(a1, q1, z0), p(a1, q1, z1), p(a0, q1, z1)); quad(key('in', .22), p(a0, q0, z0), p(a0, q1, z0), p(a0, q1, z1), p(a0, q0, z1)); quad(key('in', .22), p(a1, q1, z0), p(a1, q0, z0), p(a1, q0, z1), p(a1, q1, z1)); quad(key('in', .42), p(a0, q0, z0), p(a1, q0, z0), p(a1, q1, z0), p(a0, q1, z0)); quad(key('in', .15), p(a0, q1, z1), p(a1, q1, z1), p(a1, q0, z1), p(a0, q0, z1))
        b = am + R.uniform(-.003, .003); w = .0005; quad(('fil', c, lv), p(b - w, q0 + .12, z + .07), p(b + w, q0 + .12, z + .07), p(b + w * 1.6, q0 + .12, z + .19), p(b - w * 1.6, q0 + .12, z + .19))
        e = am + R.uniform(-.004, .004); quad(('card', c, lv), p(e - .0046, q0 + .02, z + .026), p(e + .0046, q0 + .02, z + .026), p(e + .0046, q0 + .035, z + .068), p(e - .0046, q0 + .035, z + .068))
for key, (V_, F_) in BINS.items():
    if key[0] == 'w':
        with r.to('V'): r.mesh(V_, F_, 'walnut', key[1])
    else: col = hexc(key[1] if key[0] != 'card' else '#ffe2b4'); r.mesh(V_, F_, 'glaze', tuple(x * key[2] for x in col), light={'in': 'inside', 'fil': 'filament', 'card': 'card'}[key[0]])
with r.to('V'):
    def bars(a0, a1, z0, z1, hor):         # the brass lattice
        q0, q1 = RAD, RAD + .05
        return [(P(a0, q0, z0), P(a1, q0, z0), P(a1, q0, z1), P(a0, q0, z1))] + ([(P(a0, q0, z1), P(a1, q0, z1), P(a1, q1, z1), P(a0, q1, z1)), (P(a0, q1, z0), P(a1, q1, z0), P(a1, q0, z0), P(a0, q0, z0))] if hor else [(P(a0, q1, z0), P(a0, q0, z0), P(a0, q0, z1), P(a0, q1, z1)), (P(a1, q0, z0), P(a1, q1, z0), P(a1, q1, z1), P(a1, q0, z1))])
    Q = []
    for j in range(ROWS + 1):
        z = Z0 + j * CH; big = j % 6 == 0
        for i in range(NA):
            if gate((i + .5) * dA) and -.4 < z < 3.6: continue
            Q += bars(i * dA, (i + 1) * dA, z - (.035 if big else .02), z + (.035 if big else .02), True)
    for i in range(NA):
        big = i % 5 == 0; w = .0022 if big else .0012
        for j in range(ROWS):
            z = Z0 + j * CH
            if gate(i * dA, 1.70) and -.4 < z < 3.55: continue
            Q += bars(i * dA - w, i * dA + w, z, z + CH, False)
    r.mesh([p for q in Q for p in q], [(4 * k, 4 * k + 1, 4 * k + 2, 4 * k + 3) for k in range(len(Q))], 'brass', BR)
# ---- the rest of the shaft: one glowing wall, drawn cell by cell on the web. uv counts cells.
def wall(z0, z1, n): r.grid(lambda u, v: P(2 * pi * u, RAD + .02, z0 + (z1 - z0) * v), 120, n, 'glaze', '#ffb25a', uv=lambda u, v: (u * NA, (z0 + (z1 - z0) * v - Z0) / CH), light='wall', flip=False)
wall(DEEP, Z0, 74); wall(Z1, TOP, 20)
# ribs, ring galleries with rails, and rolling ladders
with r.to('V'):
    for k in range(20):
        a = (k + .5) * 2 * pi / 20
        zs = [DEEP + (TOP - DEEP) * i / 80 for i in range(81)]
        r.sweep([(-.16, -.02), (.16, -.02), (.16, .10), (.07, .30), (-.07, .30), (-.16, .10)], [P(a, RAD - .0, z) for z in zs], 'brass', '#c8b49a', side=lambda i, a=a: (cos(a), sin(a), 0)) if 0 else r.grid(lambda u, v, a=a: (lambda o, d: P(a + o / RAD, RAD - d, DEEP + (TOP - DEEP) * v))(*[(-.16, 0), (-.16, .14), (-.07, .32), (.07, .32), (.16, .14), (.16, 0)][round(u * 5)]), 5, 90, 'brass', '#b9a78e', uv=lambda u, v: (u, (TOP - DEEP) * v), smooth=False)
    def ring(z, wide, n=120):
        pr = [(0, 0), (-wide, 0), (-wide, -.12), (-.3, -.30), (0, -.5)]
        r.grid(lambda u, v: P(2 * pi * u, RAD + .02 + pr[round(v * 4)][0], z + pr[round(v * 4)][1]), n, 4, 'brass', '#a89880', uv=lambda u, v: (u * 100, v * 2), smooth=False, flip=True)
        for h in (.5, 1.0): r.grid(lambda u, v: (lambda b: P(2 * pi * u, RAD - wide + .05 + .022 * cos(b), z + h + .022 * sin(b)))(2 * pi * v), n, 5, 'brass', BR, closed_v=True, flip=True)
        for i in range(n): a = 2 * pi * i / n; r.tube([P(a, RAD - wide + .05, z), P(a, RAD - wide + .05, z + 1.0)], .012, 'brass', n=4, caps=False)
    for z in [Z0 - .35 - 11.2 * k for k in range(14)] + [Z1 + .9 + 11.2 * k for k in range(6)]: ring(z, 1.1)
    for a, z in ((.7, Z0 - .35), (2.2, Z0 - 11.55), (4.0, Z0 - .35), (5.4, Z0 - 11.55), (1.6, Z1 + .9), (4.9, Z1 + .9), (3.6, Z0 - 22.75)):      # ladders on rails
        for s in (-1, 1): r.tube([P(a + s * .24 / RAD, RAD - .85, z), P(a + s * .24 / RAD, RAD - .16, z + 7.2)], .028, 'walnut', '#c89468', n=6)
        for k in range(22): t = (k + .7) / 22; q = RAD - .85 + .69 * t; r.tube([P(a - .24 / RAD, q, z + 7.2 * t), P(a + .24 / RAD, q, z + 7.2 * t)], .014, 'walnut', '#c89468', n=5, caps=False)
    r.grid(lambda u, v: P(2 * pi * u, (RAD + .2) * cos(v * pi / 2), TOP + 9 * sin(v * pi / 2)), 60, 10, 'copper', '#8a6a5a', flip=True)
# ---- the two doorways
for a in (0, pi):
    with r.at(T(0, C, 0), Rot(a)), r.to('A', 1.2):
        r.plate([(-1.84, -.5), (1.84, -.5), (1.84, 3.7), (-1.84, 3.7)], [[(-.95, 0), (.95, 0), (.95, 2.3)] + [(.95 * cos(pi * i / 16), 2.3 + .5 * sin(pi * i / 16)) for i in range(1, 16)] + [(-.95, 2.3)]], -.34 if 0 else .34, 'walnut', '#d8a884') if 0 else None
        with r.at(T(0, -RAD - .30, 0)):
            r.plate([(-1.86, -.5), (1.86, -.5), (1.86, 3.72), (-1.86, 3.72)], [[(-.95, -.02), (.95, -.02), (.95, 2.3)] + [(.95 * cos(pi * i / 16), 2.3 + .5 * sin(pi * i / 16)) for i in range(1, 16)] + [(-.95, 2.3)]], .42, 'walnut', '#d8a884', .008)
            for s in (-1, 1): r.box((s * 1.4, .45, 1.25), (.62, .05, 2.2), 'walnut', '#e0b48e', .02); r.box((s * 1.03, .46, 1.15), (.07, .08, 2.3), 'brass', bevel=.02)
            r.box((0, .46, 3.12), (2.9, .06, .34), 'brass', bevel=.015); r.box((0, .5, 3.74), (3.9, .24, .12), 'walnut', '#e0b48e', .03)
            for s in (-1, 1): r.box((s * 1.05, -1.6, 1.4), (.2, 3.4, 3.2), 'walnut', '#d8a884', 0)
            r.box((0, -1.6, -.06), (2.0, 3.4, .12), 'terrazzo', bevel=0); r.box((0, -1.6, 2.95), (2.3, 3.4, .2), 'walnut', '#d8a884', 0)
            with r.at(T(0, .496, 3.045), Rot(pi)): r.text('SILENCE IS NOT REQUIRED' if a == 0 else 'TO THE BRIDGE', .15, 'soot', '#3a2c1c', .004, space=1.1)
r.mesh([(-.95, C + RAD + 3.4, 0), (.95, C + RAD + 3.4, 0), (.95, C + RAD + 3.4, 2.9), (-.95, C + RAD + 3.4, 2.9)], [(0, 1, 2, 3)], 'glaze', '#a8c8ff', light='way')
r.box((0, C - RAD - 3.5, 1.4), (2, .2, 3), 'soot', bevel=0)
# ---- the bridge
W = .82; YA, YB = C - RAD - .1, C + RAD + .1
with r.to('B', 1.6):
    y = YA; k = 0
    while y < YB - .02: d = min(.145, YB - y); r.box((0, y + d / 2, -.02), (2 * W + .1, d - .006, .04), 'walnut', R.choice(['#e8bc94', '#d8a880', '#f0c8a4', '#cc9c74']), .003, seg=1, grain='long'); y += d
    for s in (-1, 1):
        r.box((s * (W - .02), C, -.13), (.09, YB - YA, .18), 'paintmetal', IRON, .01); arc = lambda t: -.3 - 3.0 * (2 * t - 1) ** 2
        r.tube([(s * (W - .02), YA + (YB - YA) * i / 40, arc(i / 40)) for i in range(41)], .07, 'paintmetal', IRON, n=10)
        for i in range(1, 20): t = i / 20; y = YA + (YB - YA) * t; r.tube([(s * (W - .02), y, -.2), (s * (W - .02), y, arc(t))], .025, 'paintmetal', IRON, n=6); r.tube([(s * (W - .02), y, -.2), (s * (W - .02), YA + (YB - YA) * (t + (.05 if t < .5 else -.05)), arc(t + (.05 if t < .5 else -.05)))], .016, 'paintmetal', IRON, n=6)
    for i in range(1, 20): y = YA + (YB - YA) * i / 20; r.box((0, y, -.16), (2 * W, .06, .10), 'paintmetal', IRON, .005)
# rails: brass, with a run of card cabinets hung in every other bay
CARDS = ['WEDDING, RAIN INDOORS', 'CARD GAME, LOST', 'COLD WEEK, BOAT HALL', 'SOUP, THIRD ATTEMPT', 'MAN ASLEEP ON STAIRS', 'TWO SISTERS, ONE SHOE', 'WHISTLING, 4 A.M.', 'PEAR, STOLEN', 'APOLOGY, THROUGH DOOR', 'BICYCLE, INSIDE A LIFT', 'FIRST TOOTH, KEPT', 'QUARREL ABOUT A CHAIR', 'CHAIR', 'SONG, WRONG WORDS', 'LETTER, NOT SENT', 'BIRTHDAY, NOBODY CAME', 'BIRTHDAY, EVERYBODY CAME', 'LONG BATH', 'CAT, UNDECLARED', 'HAIRCUT, REGRETTED', 'WAVING AT NO BOAT', 'BREAD, BURNT ON PURPOSE', 'PROPOSAL, SECOND', 'PROPOSAL, FIRST', 'RADIO, UNDER BLANKET', 'NIGHT SHIFT, DANCING', 'UMBRELLA, SHARED', 'STAIRS, COUNTED ALOUD', 'GRANDMOTHER, RUNNING', 'SNOWBALL, FROM FREEZER', 'KEY UNDER WRONG MAT', 'VERY SMALL PARADE', 'EXAM, SLEPT THROUGH', 'BRANDT, SMILING', 'LAST BOAT, 1098', 'TEA, LEFT TO GO COLD', 'PAINT, STILL WET', 'NAME, FORGOTTEN TWICE', 'TROMBONE']
CARDS += ['SPOON, BENT', 'FATHER, PRETENDING TO SLEEP', 'LIFT, STUCK, SINGING', 'WRONG FLOOR, DINNER ANYWAY', 'HICCUPS, TWO DAYS', 'GOLDFISH, STATE FUNERAL', 'HAT, RETURNED', 'HAT, NOT RETURNED', 'TWINS, SWAPPED', 'RAIN, REQUESTED', 'TOAST, DROPPED', 'SPEECH, FORGOTTEN', 'WALK HOME, THE LONG WAY', 'WET SHOES IN OVEN', 'SURPRISE, OVERHEARD', 'DOOR HELD, FAR TOO EARLY', 'DRUM KIT, ONE DAY', 'NEIGHBOUR, HUMMING', 'CAKE, STRUCTURAL', 'FIRST DAY, WRONG SCHOOL', 'LAUGHING, IN COURT', 'SOCKS, ODD, ON PURPOSE', 'GOAT, IN CORRIDOR', 'JAM, ON CEILING', 'BABY, MEETING SNOW', 'OLD MAN, SKIPPING', 'CHESS, BY SHOUTING', 'TENT, IN KITCHEN', 'KITE, INDOORS', 'POWER CUT, CANDLES', 'STILTS', 'CAROLS, IN JUNE', 'WINDOW SEAT, ALL DAY', 'LOST GLOVE, FOUND', 'CONFESSION, TO A PEAR', 'SHOUTING AT THE KETTLE', 'BATH, WITH ACCORDION', 'NOTE UNDER DOOR', 'CHOIR, ONE MEMBER', 'WALLPAPER, UPSIDE DOWN', 'SUNDAY, NOTHING', 'MONDAY, NOTHING', 'LADDER, HELD', 'MOUSE, GIVEN NAME', 'BET, HONOURED', 'SLEDGE, STAIRWELL', 'QUEUE, FRIENDLY', 'WAITING, WITH FLOWERS', 'FLOWERS, IN BIN', 'FLOWERS, OUT OF BIN', 'KNITTING, ANGRY', 'BLUE CUP, MENDED', 'HANDSTAND, AT EIGHTY', 'ECHO, ENJOYED', 'MATCH, ABANDONED, FOG', 'PIANO, CARRIED UP', 'PIANO, CARRIED DOWN', 'STEPLADDER, KISS', 'TICKLING, REGRETTED', 'PLUM, WORTH IT']
CARDS += [f"{R.randint(1, 30)} {R.choice(['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC'])} {R.randint(1, 1097)}" for _ in range(210)]
R.shuffle(CARDS); CARDS = iter(CARDS)
cw, ch, dp = .36, .20, .26; COAT, DARK, NEW = (-1, 6.0, 2, 2), (1, 10.5, 3, 2), (-1, 16.0, 2, 3)
def cabinet(s, yc, special=None):
    n, m = 5, 4
    with r.at(T(s * W, yc, .14), Rot(-s * pi / 2) if 0 else Rot(s * -pi / 2)):      # local -y looks inward, x runs along the bridge
        w, h = n * cw, m * ch
        r.box((0, dp / 2 + .012, h / 2), (w + .04, dp, h + .04), 'walnut', '#d8a884', .006) if 0 else None
        for x in [-w / 2 + i * cw for i in range(n + 1)]: r.box((x, dp / 2, h / 2), (.018, dp, h), 'brass', bevel=.004)
        for j in range(m + 1): r.box((0, dp / 2, j * ch), (w + .02, dp, .018), 'brass', bevel=.004)
        r.box((0, dp + .005, h / 2), (w + .02, .02, h + .02), 'walnut', '#c89870', .004)
        for i in range(n):
            for j in range(m):
                x = -w / 2 + (i + .5) * cw; z = j * ch + .009; tx = next(CARDS); lit = 1.0; tintc = R.choice(AMB)
                if special and (i, j) == special[0]: tx, lit = special[1], special[2]
                c = tuple(k * lit for k in hexc(tintc)); cc = cw - .02; hh = ch - .018
                if lit:
                    g = lambda q: tuple(k * q for k in c)
                    r.mesh([(x - cc / 2, dp - .01, z), (x + cc / 2, dp - .01, z), (x + cc / 2, dp - .01, z + hh), (x - cc / 2, dp - .01, z + hh)], [(0, 1, 2, 3)], 'glaze', g(.34), light='inside'); r.mesh([(x - cc / 2, .02, z), (x + cc / 2, .02, z), (x + cc / 2, dp - .01, z), (x - cc / 2, dp - .01, z)], [(0, 1, 2, 3)], 'glaze', g(.42), light='inside')
                    for q in (-1, 1): r.mesh([(x + q * cc / 2, .02, z), (x + q * cc / 2, dp - .01, z), (x + q * cc / 2, dp - .01, z + hh), (x + q * cc / 2, .02, z + hh)], [(0, 1, 2, 3)], 'glaze', g(.22), flip=q > 0, light='inside')
                    xb = x + .09; r.tube([(xb + .016 * cos(k * 2.1), .14 + .016 * sin(k * 2.1), z + .05 + k * .008) for k in range(11)], .0022, 'glaze', c, n=4, caps=False, light='filament')
                    r.box((xb, .14, z + .02), (.03, .03, .035), 'brass', bevel=.006)
                else: r.box((x, dp - .02, z + hh / 2), (cc, .01, hh), 'soot', '#5a5248', 0)
                with r.at(T(x - .055, .045, z + .004), Rot(-.12, 'X')):      # the card
                    sz = min(.021, .19 / max(6, len(tx)) * 1.55); r.box((0, 0, .032), (.205, .003, .060), 'plaster', '#f6ead0' if tx else '#c8bca4', 0, light='card' if lit else None) if 0 else r.box((0, 0, .032), (.205, .003, .060), 'paper', '#fff2d8' if tx else '#a89c86', 0, light='card' if lit else None)
                    if tx:
                        with r.at(T(0, -.0016, .026)): r.text(tx, sz, 'soot', '#1c1612' if tx != 'ELECTRICIAN, SPRING' else '#000000', .0006)
        if lit: r.light('AREA', 'cells', (0, .02, h / 2), .42, '#ffb25a', w, aim=(0, -1, h / 2 - .2), size_y=h)
YS = [2.0 + 2.0 * i for i in range(15)]
for s in (-1, 1):
    with r.to('B', 1.6):
        for z, q in ((1.06, .026),): r.tube([(s * W, YA + (YB - YA) * i / 40, z) for i in range(41)], q, 'brass', n=12)
        r.tube([(s * W, YA + (YB - YA) * i / 40, .10) for i in range(41)], .014, 'brass', n=8)
        for y in [1.0 + 2.0 * i for i in range(16)]:
            with r.at(T(s * W, y, 0)): r.lathe([(.05, 0), (.05, .02), (.022, .05), (.018, .12), (.018, .95), (.03, 1.0), (.018, 1.04)], 'brass', n=12); r.lathe([(0, 1.08), (.03, 1.09), (.036, 1.12), (.02, 1.15), (0, 1.155)], 'brass', n=12)
    for i, y in enumerate(YS):
        cab = i % 2 == (0 if s < 0 else 1); sp = {(-1, 6.0): ((2, 3), 'COAT, BLUE', 1.0), (1, 12.0): ((2, 3), '', 0), (-1, 14.0): ((4, 3), 'ELECTRICIAN, SPRING', 1.9)}.get((s, y))
        if cab:
            with r.to('B', 2.6): cabinet(s, y, sp)
        else:
            with r.to('V'): [r.tube([(s * W, y - .9 + .2 * k, .10), (s * W, y - .9 + .2 * k, 1.05)], .007, 'brass', n=5, caps=False) for k in range(10)]
# ---- the switch: a reading-lamp chain with a porcelain acorn, on a bracket halfway across
SX, SY = W, 16.0 + 1.0
with r.to('B', 3):
    r.tube([(SX, SY, 1.08), (SX, SY, 2.05), (SX - .02, SY, 2.13), (SX - .10, SY, 2.18), (SX - .36, SY, 2.18)], .016, 'brass', n=12); r.box((SX - .40, SY, 2.17), (.12, .07, .07), 'brass', bevel=.012); r.box((SX, SY, 1.55), (.05, .05, .12), 'brass', bevel=.01)
with r.at(T(SX - .40, SY, 2.13)), r.part('chain'):
    [r.lathe([(0, -.012 - k * .013), (.0042, -.006 - k * .013), (0, -k * .013)], 'brass', n=6) for k in range(38)]
    with r.at(T(0, 0, -.56)): r.lathe([(0, -.052), (.006, -.046), (.018, -.028), (.021, -.006), (.018, .004), (.024, .008), (.024, .016), (.012, .030), (.005, .040), (0, .042)], 'glaze', '#fbfaf4', n=22)
r.conduit([(SX - .06, .1, .985), (SX - .06, SY, .985), (SX - .035, SY, 1.10), (SX - .035, SY, 2.05), (SX - .30, SY, 2.225)])
# ---- light
r.light('AREA', 'night', (0, C + RAD + 3.2, 1.5), 60, '#9cc0ff', 1.8, aim=(0, C, 1.0), size_y=2.7)
r.glows('inside', 'cells', .55, .42); r.glows('filament', 'cells', 0, 14); r.glows('card', 'cells', .2, .7); r.glows('wall', 'cells', .10, .10); r.glows('way', 'night', .3, .7)
r.probe((0, 8, 1.7), (-16, 0, -16), (16, 32, 16)); r.probe((0, 24, 1.7), (-16, 0, -16), (16, 32, 16))
r.meta.update(cell=14, shaft=dict(cy=C, rad=RAD, z0=DEEP, z1=TOP), path=[[0, .2, 0, .42], [0, 2, 0, .58], [0, 30, 0, .58], [0, 32.6, 0, .5]])
if __name__ == '__main__': r.main(dict(
    a=dict(pos=(0, 1.2, 1.65), aim=(0, 20, .2), fov=85), b=dict(pos=(.35, 6.3, 1.5), aim=(-.9, 5.9, .75), fov=55), c=dict(pos=(-.35, 12, 1.65), aim=(6, 17, -14), fov=85), d=dict(pos=(-.2, 15.2, 1.6), aim=(.6, 17.2, 1.5), fov=65),
    e=dict(pos=(0, 18, 1.65), aim=(5, 32, 6), fov=85), f=dict(pos=(.3, 14.6, 1.45), aim=(-.85, 14.6, .8), fov=45)))
