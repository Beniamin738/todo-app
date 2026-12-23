# Miejsca: lombard, warsztat, targ, ulica, kartoteka. Metry, patrzymy w stronę +Y.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from lib import *
R = np.random.default_rng(11); pi = math.pi; u = lambda a, b: float(R.uniform(a, b)); W = lambda v=None: mat(round(u(.18, .4), 1) if v is None else v, .75); BR = lambda: mat(.6, .3, 1)
# ---- rekwizyty: x, y, z podstawy, skala
def clock(x, y, z, s=1): cyl(.11 * s, .06, W(.2), (x, y, z + .11 * s), (pi / 2, 0, 0)); cyl(.095 * s, .004, mat(.8), (x, y - .06, z + .11 * s), (pi / 2, 0, 0)); [box(x + .03 * s * math.sin(a), y - .067, z + .11 * s + .03 * s * math.cos(a), .008, .004, .07 * s, mat(.02), (0, a, 0), 0) for a in (u(0, 6), u(0, 6))]
def radio(x, y, z, s=1): box(x, y, z + .1 * s, .32 * s, .16, .2 * s, W(), bev=.02); cyl(.065 * s, .004, mat(.6), (x - .07 * s, y - .08, z + .1 * s), (pi / 2, 0, 0)); [cyl(.016, .02, BR(), (x + .09 * s, y - .08, z + h * s), (pi / 2, 0, 0)) for h in (.06, .13)]
def books(x, y, z, n=5):
    for i in range(n): h = u(.17, .27); box(x + i * .042, y, z + h / 2, u(.024, .038), .16, h, W(), (0, u(-.05, .05), 0), .002)
def vase(x, y, z, s=1): k = u(.7, 1.2); lathe([(.0, 0), (.05, 0), (.085 * k, .09), (.06, .17), (.028, .22), (.045, .26)], mat(.5, .25), (x, y, z), n=28, sc=(s,) * 3)
def lamp(x, y, z, s=1): lathe([(0, 0), (.07, 0), (.06, .02), (.014, .04), (.014, .24)], BR(), (x, y, z), sc=(s,) * 3); lathe([(.12, .2), (.06, .34), (.055, .34), (.115, .2)], mat(.55), (x, y, z), sc=(s,) * 3)
def suitcase(x, y, z, s=1): box(x, y, z + .13 * s, .42 * s, .18, .26 * s, W(.3), bev=.03); [box(x + q * .13 * s, y - .092, z + .2 * s, .03, .01, .05, BR()) for q in (-1, 1)]; tube([(x - .05, y, z + .26 * s), (x - .04, y, z + .3 * s), (x + .04, y, z + .3 * s), (x + .05, y, z + .26 * s)], .008, mat(.1))
def camera_(x, y, z, s=1): box(x, y, z + .05 * s, .15 * s, .07, .1 * s, mat(.12, .5), bev=.01); cyl(.036 * s, .06, mat(.3, .3, 1), (x, y - .03, z + .05 * s), (pi / 2, 0, 0)); box(x, y, z + .11 * s, .05, .05, .03, mat(.4, .3, 1))
def globe(x, y, z, s=1): lathe([(0, 0), (.07, 0), (.02, .03), (.012, .07)], BR(), (x, y, z), sc=(s,) * 3); ball(.1 * s, mat(.45, .4), (x, y, z + .17 * s)); tube([(x + .115 * s * math.cos(a), y, z + .17 * s + .115 * s * math.sin(a)) for a in np.linspace(-1.3, 1.9, 14)], .005, BR())
def tv(x, y, z, s=1): box(x, y, z + .15 * s, .38 * s, .28, .3 * s, W(.22), bev=.03); box(x - .04 * s, y - .142, z + .15 * s, .24 * s, .01, .2 * s, mat(.03, .1), bev=.004); [tube([(x, y, z + .3 * s), (x + q * .14, y, z + .52 * s)], .004, BR(), smooth=False) for q in (-1, 1)]
def horn(x, y, z, s=1): box(x, y, z + .06 * s, .26 * s, .24, .12 * s, W(.25)); lathe([(.012, 0), (.02, .12), (.05, .22), (.13, .31), (.15, .315)], mat(.55, .3, 1), (x + .04, y + .04, z + .18 * s), (.95, 0, .5), sc=(s,) * 3); tube([(x + .04, y + .04, z + .12), (x + .04, y + .04, z + .2)], .012, BR())
def guitar(x, y, z, s=1, t=.08):
    P = [(0, 0), (.13, .02), (.18, .13), (.12, .25), (.1, .29), (.13, .37), (.1, .45), (0, .47)]; v = [(a, -.04, b) for a, b in P] + [(-a, -.04, b) for a, b in P[-2:0:-1]]; n = len(v); o = mesh(v + [(a, .04, c) for a, _, c in v], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], mat(.42, .3), False, (x, y, z), (0, t, 0), s); q = o.modifiers.new('b', 'BEVEL'); q.width = .02; q.segments = 3
    c, sn = math.cos(t), math.sin(t); at = lambda h: (x + h * sn * s, y - .045 * s, z + h * c * s); cyl(.045 * s, .003, mat(.02), at(.3), (pi / 2, 0, 0)); box(*at(.7), .05 * s, .03, .62 * s, mat(.12), (0, t, 0)); box(*at(1.06), .075 * s, .03, .15 * s, mat(.2), (0, t, 0)); [tube([(at(.14)[0] + k * .008, y - .062 * s, at(.14)[2]), (at(1.0)[0] + k * .006, y - .066 * s, at(1.0)[2])], .0012, mat(.9, .2, 1), smooth=False) for k in (-1.5, -.5, .5, 1.5)]
def frame(x, y, z, w, h, r=(0, 0, 0)): box(x, y, z, w, .03, h, mat(.5, .4), r, .01); box(x, y - .014, z, w - .07, .02, h - .07, mat(round(u(.08, .3), 1)), r, 0)
PROPS = [clock, radio, vase, lamp, suitcase, camera_, globe, tv, horn, lambda x, y, z, s=1: books(x - .1, y, z)]
def rack(x0, x1, y, zs, d=.3, step=.3, m=None, gap=.12):
    for z in zs:
        box((x0 + x1) / 2, y, z - .015, x1 - x0, d, .03, m or W(.2)); x = x0 + .16
        while x < x1 - .1:
            if u(0, 1) > gap: PROPS[int(R.integers(len(PROPS)))](x, y + u(-.03, .03), z, u(.8, 1.12))
            x += step * u(.9, 1.35)
def bulb(x, y, z, p, top=3, s=.045, e=30): ball(s, mat(1, .5, 0, e), (x, y, z)); cyl(.022, .05, mat(.1), (x, y, z + s)); tube([(x, y, z + .06), (x, y, top)], .006, mat(.05), smooth=False); light('POINT', (x, y, z - .07), p, size=.04)
def shade(x, y, z, p, top=3, s=1): lathe([(.27, 0), (.24, .05), (.09, .14), (.05, .2), (.04, .2), (.08, .13), (.235, .04), (.262, 0)], mat(.3, .4), (x, y, z), sc=(s,) * 3); ball(.05 * s, mat(1, .5, 0, 26), (x, y, z + .04 * s)); tube([(x, y, z + .2 * s), (x, y, top)], .008, mat(.05), smooth=False); light('SPOT', (x, y, z + .02), p, (x, y, z - 1), .06, 125, .35)
def person(x, y, h=1.75, hat=0, face=0, m=None, lean=0):
    m = m or mat(.12, .8); k = h / 1.75; lathe([(0, 0), (.2, 0), (.25, .5), (.23, .95), (.25, 1.25), (.21, 1.42), (.08, 1.5), (.06, 1.55)], m, (x, y, 0), (lean, 0, face), 24, (k * 1.05, k * .72, k)); ball(.105 * k, mat(.4), (x, y, 1.63 * k), (.88, 1, 1.12)); [tube([(x + s * .22 * k, y, 1.38 * k), (x + s * .29 * k, y - .03, 1.05 * k), (x + s * .2 * k, y - .2, .92 * k)], .055 * k, m) for s in (-1, 1)]
    if hat == 1: lathe([(0, .13), (.08, .12), (.1, .03), (.17, .02), (.17, .012), (.1, .012)], mat(.08, .9), (x, y, 1.66 * k), sc=(k,) * 3)
    if hat == 2: ball(.13 * k, m, (x, y + .02, 1.64 * k), (1, 1.1, 1.2))
    if hat == 3: ball(.115 * k, mat(.25), (x, y, 1.68 * k), (1, 1, .8))
def umbrella(x, y, z, s=1): lathe([(0, .24), (.2, .2), (.42, .1), (.56, 0), (.55, 0), (.4, .09), (0, .22)], mat(.07, .3), (x, y, z), n=8, sc=(s,) * 3); tube([(x, y, z - .7), (x, y, z + .3)], .009, mat(.5, .3, 1), smooth=False)
def wall(x, y, z, sx, sy, sz, m=None): return box(x, y, z, sx, sy, sz, m or W(.3), bev=0)
def tenement(x, y, w, h, lit=.25):
    wall(x, y + 1, h / 2, w, 2, h, mat(.13, .9)); n = max(2, int(w / 1.1))
    for i in range(n):
        for j in range(1, int(h / 1.25)): a = x - w / 2 + (i + .5) * w / n; box(a, y - .01, j * 1.25 + .5, .5, .06, .8, mat(1, .5, 0, 2.2) if u(0, 1) < lit else mat(.02, .1), bev=0); box(a, y - .04, j * 1.25 + .06, .66, .12, .06, mat(.35)); box(a, y - .05, j * 1.25 + .5, .03, .05, .8, mat(.2), bev=0); box(a, y - .04, j * 1.25 + .94, .62, .1, .06, mat(.35))
    wall(x, y - .08, h, w + .2, .3, .14, mat(.3))

def shop():
    wall(0, 1, -.05, 6, 9, .1, mat(.2, .35)); wall(0, 1, 2.95, 6, 9, .1, mat(.15)); [wall(s * 1.75, 1, 1.45, .1, 6, 3, mat(.2)) for s in (-1, 1)]
    # front z drzwiami i witryną
    for x, w in ((-1.5, .5), (-.18, .14), (1.62, .3)): wall(x, 3.4, 1.45, w, .14, 3, mat(.22))
    wall(.7, 3.4, .35, 1.7, .16, .8, mat(.25)); wall(0, 3.4, 2.72, 3.6, .14, .5, mat(.22)); wall(-.75, 3.4, 2.3, 1.1, .1, .08, mat(.4)); [box(x, 3.4, 1.2, .1, .07, 2.4, mat(.35)) for x in (-1.2, -.3)]; box(-.75, 3.4, .45, .9, .06, .85, mat(.3)); box(-.75, 3.4, 2.17, .9, .07, .1, mat(.35)); box(-.75, 3.38, 1.02, .9, .05, .05, BR()); [box(x, 3.4, 1.6, .035, .06, 2, mat(.35)) for x in (.7,)]; box(.7, 3.4, 1.98, 1.6, .06, .035, mat(.35))
    f = os.environ.get('ART_FONT', ''); f = f if os.path.exists(f) else None; t = text('LOMBARD', .27, mat(1, .5, 0, 5), (.7, 3.36, 2.17), (pi / 2, 0, 0), font=f); t.scale = (-1, 1, 1)
    # ulica za szybą
    wall(0, 9, -.05, 30, 11, .1, mat(.3, .12)); [tenement(x, 8.5, 3.2, h, .3) for x, h in ((-5, 7), (-1.6, 8), (1.8, 6.5), (5.2, 8))]; tube([(1.15, 5.6, 0), (1.15, 5.6, 2.3)], .04, mat(.2)); ball(.13, mat(1, .5, 0, 16), (1.15, 5.6, 2.42)); light('POINT', (1.15, 5.3, 2.4), 900, size=.1); light('AREA', (-.3, 6.2, 3.4), 700, (-.5, 2.4, .6), 1.2); light('AREA', (0, 4.6, 5), 900, (0, 8.4, 2.5), 2); person(-1.6, 6.4, 1.75, 1)
    rack(-1.68, -1.02, 1.05, (.85, 1.32, 1.78, 2.22), .3, .33); rack(-1.68, -1.15, 2.1, (.9, 1.4, 1.9, 2.35), .3, .3); rack(1.0, 1.68, 1.0, (.8, 1.24, 1.7, 2.14), .3, .33); rack(1.2, 1.68, 2.2, (.9, 1.4, 1.9, 2.35), .3, .3)
    guitar(-.98, 1.7, 1.75, .85, .06); guitar(1.02, 1.8, 1.7, .85, -.06); [tube([(x, 1.75, 2.9), (x, 1.75, 2.72)], .003, mat(.5), smooth=False) for x in (-.92, .96)]
    # lada
    box(0, -.52, .97, 3.4, .56, .07, mat(.42, .18), bev=.02); box(0, -.79, .9, 3.4, .03, .1, mat(.2)); lathe([(0, 0), (.055, 0), (.05, .012), (.045, .03), (.02, .05), (0, .052)], mat(.6, .15, 1), (-.5, -.6, 1.005)); ball(.007, mat(.7, .2, 1), (-.5, -.6, 1.062)); box(.62, -.5, 1.02, .2, .28, .035, mat(.15), (0, 0, .25)); box(.62, -.5, 1.043, .17, .25, .012, mat(.85), (0, 0, .25), 0); tube([(.7, -.56, 1.055), (.58, -.42, 1.06)], .005, mat(.02), smooth=False)
    shade(-.52, -.36, 2.14, 75, 2.95, .9); light('AREA', (0, .9, 2.8), 30, (0, 2.6, 1), .5); light('AREA', (-.5, -.2, 2.5), 55, (-1.5, 1.4, 1.4), .15); light('AREA', (.6, -.2, 2.6), 42, (1.5, 1.4, 1.3), .15); light('AREA', (0, 1.2, 2.7), 34, (0, 3.4, 1.5), .4); camera((0, -1.75, 1.72), (0, 1, 1.42), 58)
def street():
    wall(0, 6, -.05, 30, 24, .1, mat(.3, .13)); [box(x * .34 + (.17 if y % 2 else 0), y * .26 - 1.9, .004, .32, .24, .02, mat(.24, .16), bev=.02) for y in range(17) for x in range(-9, 10)]; wall(0, 3.5, .06, 14, 1.9, .14, mat(.3, .2)); y = 4.4
    wall(0, y + .25, 5.4, 5.4, .3, 5.2, mat(.2, .9)); [wall(s * 2.5, y + .2, 1.5, .5, .4, 3, mat(.25)) for s in (-1, 1)]
    for r in range(3):
        for x in (-1.55, 0, 1.55): z = 3.9 + r * 1.75; on = (r, x) == (0, 1.55); box(x, y + .07, z + .35, .8, .06, 1.15, mat(1, .5, 0, 1.6) if on else mat(.02, .08), bev=0); [box(x + k, y + .02, z + .35, .035, .05, 1.15, mat(.4), bev=0) for k in (-.4, 0, .4)]; box(x, y + .02, z + .55, .8, .05, .035, mat(.4), bev=0); box(x, y - .02, z - .28, 1.05, .2, .08, mat(.4)); box(x, y, z + .98, 1, .16, .1, mat(.4))
    wall(0, y - .03, 2.86, 5.2, .5, .62, mat(.1, .5)); f = os.environ.get('ART_FONT', ''); text('LOMBARD', .6, mat(1, .5, 0, 5), (0, y - .3, 2.86), font=f if os.path.exists(f) else None); wall(0, y - .1, 3.2, 5.5, .7, .07, mat(.4))
    # witryna i drzwi
    wall(.75, y + .1, .4, 2.6, .3, .7, mat(.16)); [box(x, y, 1.55, .07, .1, 2.2, mat(.35)) for x in (-.5, .8, 2.05)]; box(.78, y, .78, 2.6, .16, .07, mat(.45)); box(-1.3, y + .35, 1.25, 1, .06, 2.3, mat(.2)); box(-1.3, y + .3, 1.65, .66, .04, 1.15, mat(1, .5, 0, 1.1), bev=0); [box(-1.3 + k * .37, y + .27, 1.65, .05, .05, 1.2, mat(.3)) for k in (-1, 0, 1)]; [box(x, y + .1, 1.4, .12, .4, 2.5, mat(.3)) for x in (-1.9, -.7)]; ball(.03, BR(), (-.92, y + .24, 1.15))
    wall(.8, y + 1.5, 1.6, 2.8, .05, 2.4, mat(.35)); rack(-.4, 2, y + .5, (.85,), .5, .34); rack(-.4, 2, y + 1.0, (1.45, 1.95), .3, .3); light('AREA', (.8, y + .3, 2.5), 60, (.8, y + .9, 1), 1.2); light('AREA', (.8, y - .15, 2.5), 45, (.8, y - 2.2, .2), 1.6)
    # znak lombardu: trzy kule
    tube([(-2.4, y - .1, 4.35), (-2.4, y - 1.05, 4.5)], .025, mat(.4)); [(tube([(-2.4 + a, y - .95, 4.45), (-2.4 + a, y - .95, 4.1 - b)], .01, mat(.4), smooth=False), ball(.13, mat(.8, .15, 1), (-2.4 + a, y - .95, 4.0 - b))) for a, b in ((-.17, 0), (.17, 0), (0, .24))]
    tube([(1.95, 2.55, 0), (1.95, 2.55, 3.3), (1.8, 2.5, 3.6), (1.5, 2.45, 3.62)], .045, mat(.14)); lathe([(.2, 0), (.1, .12), (.04, .16)], mat(.2), (1.45, 2.45, 3.45)); ball(.09, mat(1, .5, 0, 22), (1.45, 2.45, 3.45)); light('SPOT', (1.45, 2.45, 3.42), 520, (1.2, 2.5, 0), .08, 128, .5)
    person(-.62, 1.75, 1.76, 0, m=mat(.07, .5)); umbrella(-.58, 1.72, 1.86, 1.05); light('AREA', (-4, -1.5, 6.5), 260, (0, 4, 4.8), 2); light('AREA', (-3.4, 3, .8), 24, (-1, 2, .8), .8); camera((.05, -4.1, 1.35), (0, 4, 2.55), 40)
def market():
    wall(0, 6, -.05, 40, 24, .1, mat(.28, .2)); [box(x * .4 + (.2 if y % 2 else 0), y * .3 - .6, .003, .38, .28, .02, mat(.22, .2), bev=.02) for y in range(12) for x in range(-9, 10)]; [tenement(x, 11, 3.4, h, .2) for x, h in ((-8.6, 8), (-5, 6.5), (-1.4, 8.5), (2.2, 7), (5.8, 9), (9.4, 7))]
    for x, y, r, st in ((-2.1, 3.2, .12, 1), (2.15, 3.5, -.1, 0), (-1.2, 6.8, .02, 0), (1.6, 7.2, 0, 1), (4.4, 6.6, 0, 1), (-4.6, 6.6, 0, 0)):
        box(x, y, .78, 2.1, .85, .06, mat(.35)); box(x, y - .4, .4, 2.05, .03, .76, mat(.45 if st else .15, .9)); [box(x + a, y + b, 1.2, .05, .05, 2.4, mat(.25)) for a in (-1, 1) for b in (-.45, .5)]
        for i in range(8): box(x - .96 + i * .275, y - .1, 2.36, .27, 1.35, .02, mat(.55 if i % 2 else .1, .9), (.3, 0, 0), 0); box(x - .96 + i * .275, y - .75, 2.07, .27, .015, .18, mat(.55 if i % 2 else .1, .9), bev=0)
        q = x - .8
        while q < x + .85: PROPS[int(R.integers(len(PROPS)))](q, y + u(-.12, .12), .81, u(.85, 1.2)); q += u(.27, .4)
        bulb(x - .3, y - .3, 1.92, 95, 2.3); light('AREA', (x, y - 1.6, 1.9), 30, (x, y, 1), .3); person(x + u(-.3, .5), y + .8, u(1.65, 1.8), int(u(1, 4)), pi)
    # koc z towarem na pierwszym planie
    box(.1, 1.15, .02, 1.7, .9, .02, mat(.4, .95), (0, 0, .06)); [p(x, y, .035, s) for p, x, y, s in ((suitcase, -.45, 1.4, 1), (radio, .1, 1.35, 1), (clock, -.1, .95, .9), (globe, .55, 1.3, 1), (camera_, .3, .95, 1), (vase, -.5, .95, .7), (camera_, .68, .92, .9))]
    person(-.62, 2.35, 1.78, 1, m=mat(.1, .6)); person(.55, 4.6, 1.7, 2); person(.95, 4.75, 1.74, 3); person(-.3, 8.6, 1.75, 1); [tube([(-4.5 + i * 3, 4.6, 3 + .1 * (i % 2)), (-3 + i * 3, 4.6, 2.72), (-1.5 + i * 3, 4.6, 3 + .1 * ((i + 1) % 2))], .008, mat(.05)) for i in range(3)]; [(ball(.05, mat(1, .5, 0, 24), (-4.2 + i * .93, 4.6, 2.82 + .1 * abs(math.sin(i * 1.05)))), light('POINT', (-4.2 + i * .93, 4.5, 2.7), 26, size=.04)) for i in range(10)]
    light('AREA', (-.9, .1, 2.2), 95, (.1, 1.3, 0), .2); light('AREA', (0, 7.8, 7), 1500, (0, 11, 3), 4); light('AREA', (2.4, 1.2, 2.4), 90, (-.4, 2.6, 1.2), .3); camera((.05, -1.7, 1.5), (0, 4, 1.32), 60)
def bench(cam=0):
    [box(0, i * .16 - .5, -.03, 3, .155, .06, mat(.38, .4), bev=.006) for i in range(8)]; wall(0, .86, .7, 4, .05, 1.8, mat(.2, .9)); [cyl(.006, .004, mat(.01), (-1.4 + i * .1, .833, .3 + j * .1), (pi / 2, 0, 0), n=8) for i in range(29) for j in range(10)]
    ir = mat(.6, .3, 1); wd = mat(.42, .5); y = .8
    def driver(x, z, s=1): cyl(.017 * s, .11 * s, wd, (x, y, z)); cyl(.005 * s, .15 * s, ir, (x, y, z - .15 * s))
    def spanner(x, z, s=1): box(x, y, z, .022 * s, .012, .2 * s, ir); [tube([(x + .026 * s * math.cos(a), y, z + q * .12 * s + .026 * s * math.sin(a)) for a in np.linspace(q * pi / 2 + .6, q * pi / 2 + 2 * pi - .6, 14)], .009 * s, ir) for q in (-1, 1)]
    def hammer(x, z, s=1): cyl(.013 * s, .28 * s, wd, (x, y, z - .24 * s)); box(x, y, z + .05 * s, .13 * s, .035, .04 * s, ir); lathe([(.008, 0), (.02, .05)], ir, (x + .06 * s, y, z + .05 * s), (0, pi / 2, 0))
    def saw(x, z): tube([(x - .16, y, z), (x - .16, y, z + .1), (x + .13, y, z + .1), (x + .13, y, z)], .007, ir, smooth=False); box(x - .015, y, z, .3, .003, .018, ir, bev=0); cyl(.016, .1, wd, (x + .15, y, z - .06))
    def pliers(x, z): [tube([(x + k * .012, y, z + .09), (x + k * .02, y, z + .02), (x - k * .004, y, z - .01), (x - k * .035, y, z - .08), (x - k * .028, y, z - .15)], .009, ir if k > 0 else mat(.3)) for k in (-1, 1)]
    for i in range(5): driver(-1.02 + i * .085, .86, 1.15 - i * .1)
    for i in range(5): spanner(-.42 + i * .085, .84 - i * .012, 1.1 - i * .12)
    hammer(.12, .84); pliers(.3, .84); saw(.62, .82); hammer(.92, .84, .85); pliers(1.08, .83); box(-.2, .8, .56, 2.2, .12, .02, mat(.4)); [cyl(.033, u(.08, .12), mat(.5, .1), (-1.15 + i * .1, .78, .57)) for i in range(5)]; books(.32, .78, .57, 6); clock(.75, .8, .57, .95)
    # imadło, cewka, części
    box(.62, .28, .06, .16, .2, .1, mat(.22, .4, 1)); box(.56, .28, .15, .05, .18, .09, mat(.3, .35, 1)); box(.67, .28, .15, .05, .18, .09, mat(.3, .35, 1)); cyl(.013, .24, ir, (.68, .28, .13), (0, pi / 2, 0)); cyl(.006, .16, ir, (.9, .28, .05)); lathe([(.045, 0), (.045, .01), (.02, .012), (.02, .06), (.045, .062), (.045, .072), (0, .072)], wd, (-.46, .42, 0)); [tube([(-.46 + .025 * math.cos(a), .42 + .025 * math.sin(a), .014 + a * .0022) for a in np.linspace(0, 18, 50)], .0024, ir)]
    for i in range(11): a, r = u(0, 6), u(.33, .46); [cyl(.012, .005, ir, (r * math.cos(a), .05 + r * .6 * math.sin(a), 0), n=6), lathe([(.012, 0), (.03, 0), (.03, .006), (.012, .006)], BR(), (r * math.cos(a) * 1.05, .02 + r * .6 * math.sin(a), 0), n=16)][0]
    tube([(-.66, .5, 0), (-.68, .5, .38), (-.4, .36, .66), (-.22, .24, .62)], .012, ir, smooth=False); cyl(.09, .025, mat(.2, .4, 1), (-.66, .5, 0)); lathe([(.12, 0), (.1, .06), (.045, .12), (.03, .14), (.026, .14), (.095, .055), (.114, 0)], mat(.25, .35), (-.16, .2, .5), (0, .25, 0)); ball(.036, mat(1, .5, 0, 24), (-.155, .2, .53)); light('SPOT', (-.15, .2, .53), 44, (0, .08, 0), .03, 118, .5)
    light('AREA', (.1, -.1, 1.3), 16, (.1, .85, .75), .5); light('AREA', (1.2, -.5, .9), 3, (.4, .3, .1), .3)
    if cam: light('AREA', (-.6, -.2, 1.4), 8, (-.2, .85, .8), .3); camera((-.05, -.9, .8), (-.05, .8, .74), 48)
    else: light('AREA', (-.4, -.2, 1.5), 22, (0, .85, .8), .15); camera((0, -1.3, .78), (0, .3, .37), 52)
def kartoteka():
    n, m = 7, 4
    for i in range(n):
        for j in range(m):
            x, z = (i - (n - 1) / 2) * .34, j * .27 + .14; o = {(3, 1): .3, (5, 2): .14, (1, 3): .07}.get((i, j), 0); box(x, -o, z, .31, .03, .24, mat(.42, .35), bev=.012); box(x, -o - .02, z + .035, .13, .008, .06, mat(.85), bev=.002); box(x, -o - .02, z + .035, .15, .006, .08, BR()); tube([(x - .035, -o - .018, z - .045), (x - .03, -o - .05, z - .05), (x + .03, -o - .05, z - .05), (x + .035, -o - .018, z - .045)], .006, BR())
            if o: [box(x + s * .145, -o / 2, z, .012, o, .2, mat(.3)) for s in (-1, 1)]; [box(x + u(-.004, .004), -o + .04 + k * .017, z + .03 + u(-.01, .025), .26, .002, .2, mat(.8), (u(-.1, .06), 0, 0), 0) for k in range(int(o / .017) - 1)]
    wall(0, .1, .55, 4, .14, 1.4, mat(.16)); wall(0, .02, 1.2, 4, .3, .05, mat(.35)); lamp(-.75, -.02, 1.22, 1); globe(.8, 0, 1.22, .9); books(.2, .02, 1.22, 7); clock(-.25, .04, 1.22, .9); shade(.0, -.62, 1.62, 34, 3, .6); light('AREA', (-1.4, -1.2, 1), 7, (0, 0, .6), .3); camera((0, -1.75, .98), (0, 0, .86), 52)
def slot(off=0):
    m = mat(.4, .5); box(0, .24, .2, .5, .02, .5, mat(.22), bev=0); [box(x, 0, .2, .02, .5, .5, m, bev=.003) for x in (-.21, .21)]; [box(0, 0, z, .5, .5, .02, m, bev=.003) for z in (0, .4)]
    if off: [box(u(-.01, .01), -.26, z, .47, .015, .085, mat(round(u(.25, .5), 1)), (0, u(-.05, .05), 0)) for z in (.06, .155, .25, .345)]; [ball(.005, BR(), (x, -.27, z)) for x in (-.2, .2) for z in (.06, .155, .25, .345)]; light('AREA', (-.4, -.9, .7), 3, (0, 0, .2), .1)
    else: light('AREA', (0, -.16, .385), 3.2, (0, .1, 0), .1); light('AREA', (-.3, -1, .7), 2.4, (0, 0, .2), .1)
    camera((0, -1.15, .24), (0, 0, .2), 21.4)
def blat():
    [box(i * .19 - 1.1, .4, -.03, .186, 4, .06, mat(.34, .5), bev=.005) for i in range(13)]; box(0, .3, .004, 1.3, 1.6, .008, mat(.1, .9), bev=.02); [cyl(.02, .008, mat(.6, .3, 1), (u(-.9, .9), u(-.6, 1.4), .005), n=6) for _ in range(9)]; light('SPOT', (-.3, .3, 1.7), 60, (0, .35, 0), .1, 62, .9); camera((0, -.9, 1.9), (0, .28, 0), 38)
# ozdoby do lombardu: osobne nakładki w tym samym kadrze i świetle co lada
def deco(n):
    y, z = -.42, 1.005
    if n == 'roslina':
        x = -.6; y = -.36; lathe([(0, 0), (.06, 0), (.085, .13), (.075, .13), (.065, .1), (0, .1)], mat(.4), (x, y, z))
        for i in range(17): a, r = i * 2.4, u(.1, .2); tube([(x, y, z + .1), (x + math.cos(a) * r * .5, y + math.sin(a) * r * .4, z + u(.24, .36)), (x + math.cos(a) * r * 1.2, y + math.sin(a) * r * .6, z + u(.1, .28))], .007, mat(.35)); [ball(.016, mat(.45), (x + math.cos(a) * r * (.4 + .8 * t), y + math.sin(a) * r * .5 * t, z + .27 - .1 * t * t), (1.6, .5, .7), 8) for t in (.2, .5, .8)]
    if n == 'gramofon': x = .6; y = -.34; box(x, y, z + .06, .3, .28, .12, mat(.25)); cyl(.12, .01, mat(.05, .2), (x, y, z + .122)); lathe([(.012, 0), (.02, .1), (.05, .2), (.13, .28), (.17, .29), (.165, .296), (.125, .285), (.045, .205), (.01, .1)], mat(.6, .25, 1), (x - .02, y + .08, z + .24), (1.0, 0, -.5)); tube([(x + .1, y + .1, z + .12), (x + .1, y + .12, z + .25), (x - .02, y + .09, z + .24)], .012, BR())
    if n == 'kot':
        x, f = .27, mat(.06, .7); z = 1.0; y = -.56; lathe([(0, 0), (.075, .005), (.085, .05), (.06, .13), (.04, .17), (0, .18)], f, (x, y, z), sc=(1, 1.1, 1)); ball(.052, f, (x, y - .02, z + .2), (1, .95, .92)); [lathe([(.02, 0), (0, .05)], f, (x + k * .03, y - .015, z + .232), (0, k * .25, 0), 10) for k in (-1, 1)]; [ball(.0085, mat(1, .5, 0, 7), (x + k * .02, y - .062, z + .207), (1, .6, .75), 12) for k in (-1, 1)]; [ball(.024, f, (x + k * .035, y - .075, z + .015), (1, 1.4, .8)) for k in (-1, 1)]; tube([(x + .06, y + .03, z + .02), (x + .16, y - .02, z + .02), (x + .2, y - .09, z + .02), (x + .14, y - .12, z + .03)], .014, f)
    if n == 'lampki': [ball(.028, mat(1, .5, 0, 14), (-1.35 + i * .3, .9, 2.52 - .13 * abs(math.sin(i * pi / 4.5)))) for i in range(10)]; tube([(-1.35 + i * .3, .9, 2.56 - .13 * abs(math.sin(i * pi / 4.5))) for i in range(10)], .004, mat(.5))
    if n == 'plakat': x, y, z = -.75, 3.3, 1.66; box(x, y, z, .62, .01, .86, mat(.7), bev=0); box(x, y - .008, z + .06, .54, .006, .6, mat(.1), bev=0); f = os.environ.get('ART_FONT', ''); text('RUNDA 12', .13, mat(.02), (x, y - .012, z - .33), font=f if os.path.exists(f) else None); [(ball(.07, mat(.8), (x + k * .13, y - .012, z + .22), (1, .08, 1.15)), ball(.12, mat(.8), (x + k * .15, y - .012, z), (1, .05, 1.35)), ball(.055, mat(.95), (x + k * .03, y - .02, z + .17), (1, .1, 1))) for k in (-1, 1)]; light('AREA', (x, 2.6, 1.7), 8, (x, y, z), .3)
    if n == 'makatka': f = os.environ.get('ART_FONT', ''); t = text('SKUP', .3, mat(1, .5, 0, 6), (.72, 3.2, 1.62), font=f if os.path.exists(f) else None); [tube([(x, 3.2, 1.75), (x, 3.2, 2.2)], .004, mat(.5), smooth=False) for x in (.5, .95)]; tube([(.36, 3.21, 1.46), (1.08, 3.21, 1.46), (1.08, 3.21, 1.8), (.36, 3.21, 1.8)], .012, mat(1, .5, 0, 5), True, False)
    light('SPOT', (-.52, -.36, 2.16), 75, (-.52, -.36, 1), .06, 125, .35); light('AREA', (.5, -1.3, 2.4), 9, (0, -.4, 1.1), .3); camera((0, -1.75, 1.72), (0, 1, 1.42), 58)
# funkcja, szerokość, wysokość, ustawienia rycia (expo – jasność, vig – ściemnienie brzegów, at – środek światła)
D = dict(
    sklep=(shop, 900, 860, dict(expo=.42, vig=2.3, at=(.42, .5), pitch=4.4)), ulica=(street, 900, 1950, dict(pitch=4.6, expo=1.0)), targ=(market, 900, 560, dict(pitch=4.2, expo=.3, vig=2.4, at=(.45, .6))),
    stol=(bench, 900, 720, dict(expo=.34, vig=2.6, at=(.48, .62))), sciana=(lambda: bench(1), 900, 430, dict(expo=.4, vig=2.5, at=(.55, .35))), kartoteka=(kartoteka, 900, 430, dict(expo=.55, vig=2.4, at=(.5, .4))),
    slot=(slot, 260, 270, dict(pitch=3.4, expo=.42, vig=1.6, at=(.5, .75))), deski=(lambda: slot(1), 260, 270, dict(pitch=3.4, expo=.5)), blat=(blat, 600, 1000, dict(pitch=4.6, expo=4)))
def finish(n, r):
    _, w, h, o = D[n]; o = dict(dict(pitch=4.8, wash=.26, cav=.5, sharp=.6, lo=.03, hi=.88), **o); save(woodcut(r, **o), f'{n}.webp', None, 60, (w, h))
if __name__ == '__main__':
    k = float(os.environ.get('K', 1))
    if sys.argv[1:2] == ['ozdoby']:
        import json; bb = {}
        for n in sys.argv[2:] or ('roslina', 'gramofon', 'kot', 'lampki', 'plakat', 'makatka'):
            R = np.random.default_rng(3); reset(); deco(n); r = render(1125, 1075, 40, True); np.savez(f'{OUT}/o_{n}.npz', **r); a = nd.gaussian_filter(r['A'], .6); o = woodcut(r, pitch=4.6, wash=.3, cav=.6, sharp=.6, lo=.03, hi=.88, expo=.8); ys, xs = np.where(a > .03); t, b, l, q = max(0, ys.min() - 2), ys.max() + 3, max(0, xs.min() - 2), xs.max() + 3; save(o[t:b, l:q], f'o-{n}.webp', a[t:b, l:q], 74, (int((q - l) * .8), int((b - t) * .8))); bb[n] = [round(float(v), 2) for v in (l / 11.25, t / 10.75, (q - l) / 11.25, (b - t) / 10.75)]
        print(json.dumps(bb)); sys.exit()
    post = sys.argv[1:2] == ['post']  # samo rycie na zapisanych renderach
    for n in sys.argv[1 + post:] or D:
        if not post: f, w, h, _ = D[n]; R = np.random.default_rng(11); reset(); f(); np.savez(f'{OUT}/{n}.npz', **render(int(w * 1.25), int(h * 1.25), 40))
        finish(n, np.load(f'{OUT}/{n}.npz'))
