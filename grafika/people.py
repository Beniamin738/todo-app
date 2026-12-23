from heads import *
sk = lambda v: mat(v, .62)
def kolekcjoner():
    head(dict(w=.93, gaunt=1, age=1, hook=1, nose=1.35, nlen=1.08, brow=1.1, eye=.72, lips=.55, neck=.86, look=(.12, -.1), chin=.9), sk(.62)); brows(mat(.7, .9), ang=.1, thick=.36)
    f = F((-10, -9, -9), (10, 13, 8), .2); shell(f, .93, .5); f.cut(f.ell((0, -8, -2), (7.6, 9.2, 12)), .6); groove(f, 3, .8, 2); f.d = np.maximum(f.d, -8.5 - f.Z); f.out(mat(.75, .8))
    felt = mat(.09, .9); lathe([(.0, .118), (.03, .125), (.07, .118), (.083, .085), (.088, .052), (.13, .043), (.158, .052), (.157, .055), (.13, .048), (.088, .05)], felt, (0, .004, .004), (-.1, .05, 0), 64, (1, 1.17, 1)); lathe([(.0895, .052), (.0905, .054), (.0885, .076), (.087, .076)], mat(.02, .4), (0, .004, .004), (-.1, .05, 0), 64, (1, 1.17, 1))
    for x in (-1, 1): tube([(x * .033 + .0235 * math.cos(a), -.106 + .004 * abs(math.cos(a)), -.004 + .021 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 24)[:-1]], .0011, mat(.8, .2, 1), True); tube([(x * .056, -.103, 0), (x * .068, -.06, .004), (x * .073, 0, .0)], .001, mat(.8, .2, 1), False, False)
    tube([(-.01, -.106, 0), (0, -.109, .003), (.01, -.106, 0)], .0011, mat(.8, .2, 1)); body(mat(.07, .8), .92, 1); collar(mat(.1, .8), 6.6, 8, -20, gap=3); collar(mat(.85, .8), 5.4, 4, -18.5, gap=1.2, flare=.3, th=.5); box(0, -.045, -.2, .03, .02, .05, mat(.35, .5), (.2, 0, 0), .006)
def zofia():
    head(dict(w=.98, age=1, nose=.9, nw=1.12, eye=.66, lips=.6, bags=1, jaw=1.04, neck=.95, brow=.8, look=(-.05, .02), smile=.12, chin=1.05), sk(.7)); brows(mat(.65, .9), thick=.24, z=2.4)
    f = F((-13, -12, -14), (13, 14, 14), .2); shell(f, 1.0, 1.1); f.cut(f.ell((0, -8.8, -1.4), (6.7, 8.4, 9.8)), .7); f.d = np.maximum(f.d, -6.5 - f.Z); f.d += .22 * np.sin((np.arctan2(f.X, f.Z - 1) + f.Y * .02) * 46) + ns((f.X, f.Y * .3, f.Z), 1.4, 4) * .5; f.out(mat(.75, .6))
    f = F((-7, 2, 5), (7, 14, 17), .2); f.add(f.ell((0, 7.6, 10.4), (5, 4.2, 4.2)), .1); a = np.arctan2(f.Z - 10.4, f.X); f.d += .35 * np.sin(a * 3 + np.hypot(f.X, f.Z - 10.4) * 2.4); f.out(mat(.8, .7))
    for x in (-1, 1): ball(.0055, mat(.9, .15), (x * .079, -.004, -.047))
    fur = mat(.32, .95); body(mat(.12, .9), .95, 3); f = F((-20, -16, -32), (20, 16, -10), .35)
    for i in range(40): a = i / 40 * 2 * math.pi; f.add(f.ell((11.2 * math.sin(a), 2.5 - 9.5 * math.cos(a), -19.5 - 3.4 * max(0, math.cos(a)) ** 2), (4, 4, 3.6)), 1.5)
    f.d += ns((f.X, f.Y, f.Z), 1.5, 3) * 2.2 + ns((f.X, f.Y, f.Z), 3.4, 5) * 1.2; f.out(fur); ball(.011, mat(.9, .2, 1), (0, -.112, -.232))
def iga():
    head(dict(w=.93, jaw=.84, gaunt=0, nose=.42, nw=.74, nlen=.93, eye=1.3, lips=1.35, brow=.35, neck=.7, chin=.72, look=(.05, 0), cheek=.1), sk(.74)); brows(mat(.03, .9), thick=.2, z=2.45)
    f = F((-4, -12, -9), (4, -6, -4), .1); [(f.add(f.cap((0, -9.32, -6.2), (x * 2.1, -8.35, -6.6), .52, .14), .2), f.add(f.cap((0, -9.2, -7.22), (x * 1.75, -8.35, -6.95), .66, .16), .2), f.cut(f.cap((0, -10, -6.68), (x * 2.7, -8.5, -6.76), .12), .1)) for x in (-1, 1)]; f.out(mat(.1, .35))
    f = F((-13, -13, -13), (13, 14, 15), .2); shell(f, .95, 1.35); f.add(f.ell((4.5, -3.5, 4), (5, 6.5, 6)), 1.5); f.add(f.ell((7.4, -1.5, -4), (2.4, 5.4, 6.2)), 1.5); f.cut(f.ell((-1.2, -9.4, -2.6), (6.8, 7.4, 8.7)), .5); f.cut(f.ell((-10.4, -2, -4), (4.2, 9, 8)), .8); f.d = np.maximum(f.d, -9.5 - f.Z - f.X * .25); groove(f, 2.4, 1.15, 6, (1, 1, .12)); f.out(mat(.03, .35))
    tube([(-.0135 + .0042 * math.cos(a), -.106, -.0455 + .0042 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14)[:-1]], .0008, mat(.9, .15, 1), True)
    for z in (-.036, -.027, -.018): tube([(-.074 + .003 * math.cos(a), .008, z + .004 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14)[:-1]], .0008, mat(.9, .15, 1), True)
    body(mat(.14, .95), .86, 2)
    f = F((-17, -14, -30), (17, 18, -6), .35)
    for i in range(32): a = i / 32 * 2 * math.pi; c = math.cos(a); f.add(f.ell((9.4 * math.sin(a), 4 - 8.4 * c, -18.4 - 3.6 * max(0, c) + 4.4 * max(0, -c)), (3.1, 3.1, 3 + 2 * max(0, -c))), 1.6)
    f.d += ns((f.X, f.Y, f.Z), .7, 3) * 1.1; f.out(mat(.2, .95)); [tube([(x * .028, -.088, -.215), (x * .034, -.115, -.27), (x * .03, -.12, -.36)], .0022, mat(.75, .8)) for x in (-1, 1)]
    cup = mat(.3, .35)
    for x in (-1, 1): cyl(.034, .02, cup, (x * .07, .005, -.165), (0, x * 1.35, 0)); cyl(.03, .008, mat(.05, .9), (x * .062, .003, -.165), (0, x * 1.35, 0))
    tube([(.082, .005, -.16), (.075, .1, -.13), (0, .135, -.115), (-.075, .1, -.13), (-.082, .005, -.16)], .0062, cup)
def handlarz():
    head(dict(w=1.08, jaw=1.13, nose=1.15, nw=1.35, eye=.7, brow=1.35, lips=.8, neck=1.22, bags=1, frown=1, look=(-.16, -.02), ear=1.05), sk(.58)); brows(mat(.05, .9), thick=.55, z=1.9, ang=-.25)
    f = F((-12, -14, -20), (12, 6, 1), .2); f.add(f.ell((0, -4.4, -8.6), (7.1, 6.6, 6.4)), .1); f.add(f.ell((0, -7.6, -12), (4.6, 3.2, 4.4)), 2.5); [f.add(f.cap((x * 7.2, -.6, -1.5), (x * 5.6, -3, -8), 1.5, 2.4), 1.4) for x in (-1, 1)]; f.cut(f.ell((0, -9.6, -6.75), (2.7, 1.7, .95)), .4); f.cut(f.ell((0, -8.4, -1.2), (5.5, 5, 4.2)), .8)
    [f.add(f.cap((x * .3, -10.1, -5.3), (x * 3.3, -8.6, -6.6), .75, .6), .4) for x in (-1, 1)]; groove(f, 2.6, 1.5, 7, (1, 1, .22)); f.out(mat(.06, .75))
    f = F((-12, -13, 1), (12, 14, 16), .2); shell(f, 1.09, 1.1); f.d = np.maximum(f.d, 2.4 - f.Z - f.Y * .06); f.add(np.maximum(np.abs(np.hypot(f.X / 1.0, (f.Y - 1.3) / 1.2) - 9.0) - .75, np.maximum(2 - f.Z, f.Z - 6)), .3); a = np.arctan2(f.X, f.Y - 1.3); f.d += .16 * np.cos(a * 62); f.out(mat(.2, .95))
    body(mat(.05, .32), 1.16, -1); collar(mat(.05, .3), 7.6, 7, -21, gap=4.6, flare=3, th=1.2); f = F((-12, -10, -26), (12, 14, -10), .3); f.add(np.maximum(np.abs(np.hypot(f.X, f.Y - 2.6) - 7.2) - .9, np.maximum(-24 - f.Z, f.Z + 14.5)), .1); f.d += .15 * np.cos(np.arctan2(f.X, f.Y - 2.6) * 50); f.out(mat(.45, .95)); tube([(.012, -.094, -.069), (.034, -.125, -.076)], .001, mat(.9, .6))
def scenograf():
    head(dict(w=.96, jaw=1.02, gaunt=.45, nose=1, nw=1.2, eye=.92, brow=.9, lips=1.4, neck=.92, look=(.02, .04), cheek=.6), sk(.36)); brows(mat(.02, .9), thick=.3, z=2.25)
    f = F((-12, -11, -6), (12, 14, 17), .2); shell(f, .97, .45); f.cut(f.ell((0, -9, -3), (7.7, 8, 9.2)), .5); f.add(f.ell((0, 1.5, 9.8), (6.2, 7.6, 4)), 1.4); f.d = np.maximum(f.d, -5 - f.Z); f.d += ns((f.X, f.Y, f.Z), 2.1, 3) * 1.7; f.out(mat(.03, .8))
    f = F((-7, -13, -14), (7, -4, -4), .16); [f.add(f.cap((x * .3, -9.75, -5.55), (x * 2.9, -8.3, -6.5), .36, .22), .3) for x in (-1, 1)]; f.add(f.ell((0, -8.9, -9.9), (1.6, 1.1, 1.5)), .3); groove(f, 5, .3, 7); f.out(mat(.02, .9))
    tube([(-.076, .008, -.036 + .006 * math.sin(a)) if 0 else (-.077 + .001 * math.cos(a), .008 + .006 * math.cos(a), -.042 + .006 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16)[:-1]], .0011, mat(.95, .12, 1), True)
    f = F((-10, -8, -26), (10, 12, -9), .25); f.add(np.maximum(np.abs(np.hypot(f.X, f.Y - 2.2) - 5.9) - .7, np.maximum(-26 - f.Z, f.Z + 12.4)), .1); f.d += .12 * np.cos(np.arctan2(f.X, f.Y - 2.2) * 44); f.out(mat(.75, .9)); body(mat(.42, .85), 1, 0)
    # szerokie klapy płaszcza
    [mesh([(x * .055, .02, -.165), (x * .1, -.055, -.2), (x * .165, -.1, -.3), (x * .1, -.128, -.33), (x * .13, -.125, -.36), (x * .02, -.135, -.5), (x * .035, -.09, -.23)], [(0, 1, 6), (1, 2, 3), (1, 3, 6), (6, 3, 4), (6, 4, 5)], mat(.5, .8)).modifiers.new('s', 'SOLIDIFY').__setattr__('thickness', .008) for x in (-1, 1)]
def zero():
    head(dict(w=.95, jaw=1, gaunt=.7, nose=.85, eye=.85, brow=.95, lips=.95, neck=.9, look=(0, 0), chin=1), sk(.66)); brows(mat(.05, .9), thick=.22, z=2.1)
    ch = mat(.55, .22, 1); dk = mat(.04, .4)
    # półmaska z metalu na szczęce i implant zamiast oka
    f = F((-9, -12, -14), (9, 4, 1), .18); f.add(f.ell((0, -2.8, -4.4), (6.55, 6.4, 8.1)), .1); f.add(f.ell((0, -7.2, -9.6), (2.6, 2.2, 2.4)), 1.4); f.cut(f.ell((0, -10, -1), (7.5, 9, 5.2)), .2); f.d = np.maximum(f.d, f.X * -1 - 6 + 0 * f.X); f.d = np.maximum(f.d, f.Z + 4.4 + f.X * .28); [f.cut(np.abs(f.Z - z - np.abs(f.X) * .22) - .1, .1) for z in (-7.2, -9)]; f.out(ch)
    lathe([(0, .012), (.009, .012), (.0095, .016), (.0155, .016), (.018, .008), (.0185, -.004)], ch, (.0318, -.083, 0), (math.pi / 2, 0, .1)); cyl(.0075, .003, mat(1, .3, 0, 9), (.0318 + .0013, -.0955, 0), (math.pi / 2, 0, .1))
    tube([(.05, -.075, -.002), (.068, -.04, -.006), (.075, .0, .01), (.068, .05, .03)], .0024, ch); [ball(.0024, ch, (.06 - i * .001, -.055 + i * .011, .03 + i * .004)) for i in range(5)]
    f = F((-11, -11, -8), (11, 14, 16), .2); shell(f, .95, .22); f.cut(f.ell((0, -8.6, -3), (7.5, 8, 9.6)), .4); f.add(f.ell((-1, 1, 10.6), (3.6, 9, 3.2)), 1); f.d = np.maximum(f.d, -5 - f.Z); groove(f, 3, .75, 9, (1, .15, 1)); f.out(mat(.72, .5))
    body(mat(.06, .25), 1, 0); collar(mat(.08, .25), 7.4, 10, -22, gap=4.4, flare=2.2, th=1.4); [tube([(x * .03, -.03, -.115), (x * .045, -.03, -.16), (x * .04, -.06, -.22)], .0035, ch) for x in (-1, 1)]
    [box(x * .19, -.03, -.245, .09, .1, .012, ch, (0, x * .32, 0)) for x in (-1, 1)]
PEOPLE = dict(kolekcjoner=kolekcjoner, babcia=zofia, studentka=iga, lowca=handlarz, dekorator=scenograf, zero=zero)
def finish(n, r):
    h, w = r['L'].shape; k = w / 900; skin = r['I'] == 1; skin = nd.binary_dilation(skin, iterations=2); ig = n == 'studentka'; o = woodcut(r, 5.6 * k ** .5, 1.0 if ig else .8, .72, wash=.3, cav=.6 if ig else 1.0, sharp=.45 if ig else .9, fine=skin, lo=.04, hi=.86)
    a = nd.gaussian_filter(r['A'], .6); save(o, f'{n}.webp', a, 74, (720, 800) if k == 1 else None)
if __name__ == '__main__':
    k = float(os.environ.get('K', 1))
    for n in sys.argv[1:] or PEOPLE:
        reset(); PEOPLE[n](); camera((.0, -1.9, -.03), (0, 0, -.095), 13.2)
        light('AREA', (-1.05, -.72, .36), 21, (0, -.05, -.05), .13); light('AREA', (.85, .5, .3), 26, (0, 0, -.05), .25); light('AREA', (.1, -1.5, -.2), 5 if n == 'studentka' else 2, (0, 0, -.05), .5)
        w, h = int(900 * k), int(1000 * k); r = render(w, h, 40, True); np.savez(f'{OUT}/{n}.npz', **r); finish(n, r)
