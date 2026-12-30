"""Paths, plants, stones, animals and small things of daily life on the land of the 1770s (owner: Claude). Called by furnish.py.
  python elmina/life.py      draws web/paths.png, the worn ground, used by render.py and by the browser
  course of the paths, plants, stones, animals, nets, hearths   I, except the lanes and the bridge, which come from the maps in terrain.json
"""
import os
import sys
from math import atan2, cos, hypot, pi, radians, sin
from random import Random

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import people
from terrain import LINES, inland

GATE = (8.2, -32.5)
FAR = (-127, -33.0)                                                 # landing below St. Jago: the nearest firm bank to the end read from the maps, 11 m from it
PATHS = [                                                           # points, width in metres
    ([GATE, (-6, -36.8), (-24, -38.0), (-42, -39.6), (-60, -38.2), (-76, -36.2), (-87.5, -35.3)], 3.4),
    ([(-125, -33.1), (-136, -32), (-150, -34), (-166, -33), (-184, -28), (-204, -25), (-232, -27), (-262, -21), (-296, -12), (-322, -15), (-340, -20)], 2.6),
    ([(-136, -32), (-146, -16), (-153, 8), (-164, 34), (-180, 58)], 1.7),    # along the river
    ([(-204, -25), (-214, -4), (-236, 22), (-262, 60), (-280, 110)], 1.5),
    ([GATE, (26, -41), (44, -45.5), (60, -48.5), (78, -56), (88, -58)], 3.0),
    ([(44, -45.5), (62, -41), (79, -34), (86, -28)], 1.6),
    ([(8.2, -31), (5.3, -59)], 3.6), ([(5.3, -59), (1.5, -117.9), (1.4, -162.7), (4.2, -188.9), (-12.7, -192.6)], 3.0),
    ([(-12.7, -192.6), (-13.7, -240.3), (-18.4, -290.7), (-22.2, -338.4), (-27, -407.5)], 2.6),
    (LINES['cross_lane_near_town_centre'], 2.2), (LINES['cross_lane_west'], 2.0), ([(-60, -38.2)] + LINES['lane_near_bridge'], 2.2),
    ([(33.2, -183.3), (58, -181), (76, -176)], 2.0)]
BOX = (-430.0, -430.0, 110.0, 130.0)                                # x0, y0, x1, y1 of the picture
FILE = os.path.join(HERE, '..', 'web', 'paths.png')


def picture():
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    k, big = 2, 2                                                   # dots to a metre, and finer while drawing
    w, h = int((BOX[2] - BOX[0]) * k), int((BOX[3] - BOX[1]) * k)
    rng = np.random.default_rng(1705)

    def soft(size):
        """Smooth random field between -1 and 1; size in metres."""
        a = rng.random((int(h / k / size) + 3, int(w / k / size) + 3)) * 255
        return np.asarray(Image.fromarray(a.astype('uint8')).resize((w, h), Image.BICUBIC), float) / 127.5 - 1

    at = lambda p: ((p[0] - BOX[0]) * k * big, (BOX[3] - p[1]) * k * big)
    ways, town = Image.new('L', (w * big, h * big)), Image.new('L', (w * big, h * big))
    d = ImageDraw.Draw(ways)
    for pts, wide in PATHS:
        p = pts
        for _ in range(3):
            p = [p[0]] + [(a[0] * s + b[0] * (1 - s), a[1] * s + b[1] * (1 - s)) for a, b in zip(p, p[1:]) for s in (.75, .25)] + [p[-1]]
        d.line([at(q) for q in p], fill=255, width=round(wide * k * big), joint='curve')
        for q in (p[0], p[-1]):
            (x, y), r = at(q), wide * k * big / 2
            d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    ImageDraw.Draw(town).polygon([at(p) for p in LINES['town_extent_partial']], fill=255)
    x, y = at(GATE)                                                 # trodden ground before the entrance
    ImageDraw.Draw(town).ellipse((x - 17 * k * big, y - 3 * k * big, x + 17 * k * big, y + 17 * k * big), fill=255)
    small = lambda im, r: np.asarray(im.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(r * k)), float) / 255
    a = small(ways, .55)
    path = np.clip((a + .16 * soft(1.3) + .10 * soft(.55) - .28) / .42, 0, 1)
    near = small(ways, 2.6) * .55
    bare = np.clip(small(town, 5) * (.62 + .22 * soft(9) + .2 * soft(3)), 0, .8)
    v = np.maximum(np.maximum(path, np.clip(near + .1 * soft(2) * (near > .03), 0, .5)), bare)
    Image.fromarray((v * 255).round().astype('uint8')).save(FILE, optimize=True)
    print(FILE, w, h, os.path.getsize(FILE))


_PIC = None


def worn(x, y):
    """How trodden the ground is, 0 to 1."""
    global _PIC
    if _PIC is None:
        import bpy
        import numpy as np
        im = bpy.data.images.load(os.path.abspath(FILE), check_existing=True)
        im.colorspace_settings.name = 'Non-Color'
        _PIC = np.array(im.pixels[:]).reshape(im.size[1], im.size[0], -1)[:, :, 0]
    h, w = _PIC.shape
    i, j = int((x - BOX[0]) / (BOX[2] - BOX[0]) * w), int((y - BOX[1]) / (BOX[3] - BOX[1]) * h)
    return float(_PIC[j, i]) if 0 <= i < w and 0 <= j < h else 0


def away(path, x, y):
    best = 1e9
    for (ax, ay), (bx, by) in zip(path, path[1:]):
        dx, dy = bx - ax, by - ay
        t = min(1, max(0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
        best = min(best, hypot(x - ax - t * dx, y - ay - t * dy))
    return best


# ---------------------------------------------------------------- things
MORE = {
    'GRASS': ((.110, .105, .030), (.270, .225, .090), 0, .9, 2, 1, .05), 'LEAF': ((.022, .042, .012), (.070, .092, .028), 0, .7, 5, 1, .1), 'LEAF_DRY': ((.075, .078, .028), (.150, .135, .055), 0, .8, 5, 1, .1),
    'TWIG': ((.070, .050, .034), (.140, .105, .072), 0, .9, 6, 1, .1), 'STONE': ((.110, .088, .066), (.250, .205, .155), 0, .9, 3, 1, .5), 'COAT_WHITE': ((.36, .31, .24), (.55, .49, .40), 0, .95, 9, 1, .4),
    'COAT_BROWN': ((.060, .034, .020), (.160, .095, .055), 0, .95, 9, 1, .4), 'COAT_DARK': ((.014, .011, .010), (.050, .036, .028), 0, .9, 9, 1, .4), 'NET': ((.120, .088, .055), (.230, .180, .120), 0, 1, 16, 1, .1),
    'MAT': ((.260, .195, .105), (.400, .320, .190), 0, .95, 14, .3, .4), 'FISH': ((.26, .27, .27), (.46, .46, .43), .15, .5, 9, 1, .1), 'ASH': ((.05, .047, .044), (.20, .19, .18), 0, 1, 7, 1, .3), 'POT': ((.070, .032, .020), (.190, .085, .048), 0, .8, 5, 1, .2)}


def shapes(F):
    from mathutils import Matrix, Vector
    T, R, S = Matrix.Translation, Matrix.Rotation, F.Shape
    light, rng, up, out = F.LIGHT > 1, Random(1637), R(-pi / 2, 4, 'Y'), {}
    PLANT = 'Plants of a dry, grazed shore. Kinds and places are imagined.'

    for v in range(4):                                              # grass
        s = S()
        for k in range(9 if light else 34):
            a, r, h = rng.uniform(0, 2 * pi), rng.uniform(0, .26), rng.uniform(.20, .55)
            d, b = Vector((cos(a), sin(a), 0)), Vector((cos(a) * r, sin(a) * r, -.04))
            side, lean = Vector((-d.y, d.x, 0)) * rng.uniform(.010, .020) * (2.2 if light else 1), rng.uniform(.2, .8) * h
            m = b + d * lean * .35 + Vector((0, 0, h * .6))
            s.add([tuple(b - side), tuple(b + side), tuple(m + side * .7), tuple(m - side * .7), tuple(b + d * lean + Vector((0, 0, h)))], [(0, 1, 2, 3), (3, 2, 4)], 'GRASS')
        out['grass%d' % v] = s.done('Grass %d' % v, 'I', PLANT, 60)
    for v in range(4):                                              # bushes
        s, wide, high = S(), rng.uniform(.6, 1.1), rng.uniform(.6, 1.25)
        for k in range(7):
            a = 2 * pi * k / 7 + rng.uniform(-.3, .3)
            tip = Vector((cos(a) * wide * .7, sin(a) * wide * .7, high * rng.uniform(.5, .9)))
            if not light:
                s.tube([(0, 0, -.1), tuple(tip * .5 + Vector((0, 0, .12))), tuple(tip)], [.03, .02, .008], 'TWIG', n=5)
        for k in range(44 if light else 620):
            a, e = rng.uniform(0, 2 * pi), rng.uniform(0, 1) ** .6
            q = Vector((cos(a) * wide * e, sin(a) * wide * e, high * (1 - e * e * .75) * rng.uniform(.25, 1)))
            q *= 1 + .18 * sin(3 * a + v) + rng.uniform(-.1, .1)
            n = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(.6, 1))).normalized()
            u = n.cross(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1)))).normalized()
            w, L = n.cross(u), rng.uniform(.05, .10) * (3.4 if light else 1)
            s.add([tuple(q - u * L), tuple(q + w * L * .42), tuple(q + u * L), tuple(q - w * L * .42)], [(0, 1, 2, 3)], 'LEAF' if v < 3 else 'LEAF_DRY')
        out['bush%d' % v] = s.done('Bush %d' % v, 'I', PLANT, 60)
    for v in range(4):                                              # stones
        s, a, b, c = S(), rng.uniform(.10, .18), rng.uniform(.08, .14), rng.uniform(.05, .09)
        ring = lambda k, z: [(cos(t) * a * k * (1 + .16 * sin(3 * t + v)), sin(t) * b * k * (1 + .14 * cos(2 * t + v)), z * c) for t in (2 * pi * i / 9 for i in range(9))]
        s.rings([ring(.8, -.9), ring(1, 0), ring(.85, .6), ring(.35, 1)], 'STONE')
        out['stone%d' % v] = s.done('Stone %d' % v, 'I', 'Loose stones. Their places are imagined.', 50)

    def beast(name, coat, about, L=.62, leg=.34, thick=.15, graze=False, horns=True, belly=None):
        """Goat or sheep, standing along +x."""
        s, z = S(), leg + thick
        body = [(-L * .56, .05, .02), (-L * .48, .13, .02), (-L * .2, .155, 0), (.05, .16, -.012), (L * .32, .15, 0), (L * .46, .115, .02), (L * .54, .06, .04)]
        s.rings([[(x, cos(t) * r * .82 * thick / .15, z + dz + sin(t) * r * 1.05 * thick / .15) for t in (2 * pi * i / 12 for i in range(12))] for x, r, dz in body], coat)
        neck = [(L * .40, z + .06), (L * .60, z + (.02 if graze else .20)), (L * .78, z + (-.16 if graze else .33))]
        s.tube([(x, 0, h) for x, h in neck], [.095, .068, .055], coat, n=10)
        hx, hz = neck[-1]
        a = radians(62 if graze else 28)
        head = [(-.06, .045), (.0, .062), (.07, .055), (.14, .036), (.185, .022)]
        s.rings([[(hx + cos(a) * x - sin(-a) * 0 + sin(a) * sin(t) * r, cos(t) * r * .8, hz + .02 - sin(a) * x + cos(a) * sin(t) * r) for t in (2 * pi * i / 10 for i in range(10))] for x, r in head], coat)
        for e in (-1, 1):
            s.add([(hx, e * .045, hz + .05), (hx - .04, e * .05, hz + .03), (hx - .05, e * .15, hz + .01), (hx - .01, e * .13, hz + .02)], [(0, 1, 2, 3)], coat)
            if horns:
                s.tube([(hx - .01, e * .03, hz + .06), (hx - .05, e * .045, hz + .13), (hx - .11, e * .06, hz + .15)], [.014, .010, .003], 'TWIG', n=6)
            for x in (-L * .40, L * .34):
                st = rng.uniform(-.05, .05)
                s.tube([(x, e * .085, z - .02), (x + st * .4 - .015, e * .085, leg * .52), (x + st, e * .08, .03), (x + st + .015, e * .08, 0)], [.055, .026, .017, .024], coat if belly is None else belly, n=8)
        s.tube([(-L * .55, 0, z + .07), (-L * .64, 0, z + .09), (-L * .70, 0, z + .04)], [.022, .016, .006], coat, n=6)
        return s.done(name, 'I', about, 60)

    GOAT = 'Goats and sheep at the town are imagined; no record of them at Elmina was looked up.'
    out['goat0'] = beast('Goat 0', 'COAT_BROWN', GOAT, belly='COAT_DARK')
    out['goat1'] = beast('Goat 1', 'COAT_WHITE', GOAT, graze=True)
    out['goat2'] = beast('Goat 2', 'COAT_DARK', GOAT, L=.52, leg=.28, thick=.13, graze=True, horns=False)
    for v, c in enumerate(('COAT_BROWN', 'COAT_WHITE')):            # hens
        s = S()
        s.rings([[(x, cos(t) * r * .8, .20 + dz + sin(t) * r) for t in (2 * pi * i / 10 for i in range(10))] for x, r, dz in ((-.15, .012, .09), (-.10, .05, .04), (-.02, .08, 0), (.06, .072, .01), (.12, .035, .06))], c)
        s.tube([(.09, 0, .24), (.13, 0, .32), (.135, 0, .36)], [.045, .028, .026], c, n=8)
        s.tube([(.14, 0, .36), (.185, 0, .35)], [.014, .003], 'TWIG', n=5)
        s.slab([(.10, .38), (.15, .375), (.15, .41), (.12, .42)], -.006, .006, 'POT')
        s.slab([(-.12, .23), (-.27, .36), (-.25, .27), (-.14, .19)], -.012, .012, 'COAT_DARK')
        for e in (-1, 1):
            s.tube([(0, e * .035, .15), (.01, e * .035, 0)], .007, 'TWIG', n=5)
        out['hen%d' % v] = s.done('Hen %d' % v, 'I', 'Hens at the houses are imagined.', 60)

    s = S()                                                         # nets on poles
    for x in (-2.6, 0, 2.6):
        s.tube([(x, 0, -.4), (x + .03, .02, 1.75)], [.045, .032], 'TWIG', n=7)
    s.tube([(-2.8, 0, 1.66), (0, 0, 1.62), (2.8, 0, 1.68)], .028, 'TWIG', n=7)
    drop = lambda x: .55 + .22 * sin(x * 1.7) + .10 * sin(x * 4.1)
    m = 10 if light else 30
    for e in (-1, 1):
        for k in range(m + 1):
            x = -2.6 + 5.2 * k / m
            for w in (.5, -.5) if not light else (.5,):
                pts = [(min(2.6, max(-2.6, x + w * t)), e * (.03 + .10 * t + .05 * sin(5 * x + 6 * t) * t), 1.66 - (1.66 - drop(x)) * t) for t in (i / 6 for i in range(0, 7, 2 if light else 1))]
                s.tube(pts, .006 if not light else .012, 'NET', n=3)
    out['net'] = s.done('Fishing net', 'I', 'Net hung up to dry. Fishing with nets is recorded for this coast; this rack and its place are imagined.')
    s = S()                                                         # mat with fish
    s.slab([(-.9, .0), (.9, 0), (.9, .03), (-.9, .03)], -.6, .6, 'MAT')
    for k in range(26):
        x, y, a = -.75 + .125 * (k % 13), (-.3, .3)[k // 13] + rng.uniform(-.04, .04), pi / 2 + rng.uniform(-.2, .2)
        s.rings([[(px, py * rr, .04 + pz * rr) for py, pz in ((1, 0), (0, .5), (-1, 0), (0, -.4))] for px, rr in ((-.13, .035), (-.10, .012), (-.02, .035), (.06, .035), (.13, .006))], 'FISH', T((x, y, .02)) @ R(a, 4, 'Z'))
    out['fish'] = s.done('Fish drying', 'I', 'Fish drying on a mat. Its place is imagined.')
    s = S()                                                         # hearth: three stones, pot, ash, wood
    s.turned([(0, .55), (.02, .5), (.035, .2), (.03, .001)], 'ASH', T((0, 0, -.01)) @ up, 16)
    for k in range(3):
        a = 2 * pi * k / 3
        s.turned([(0, .10), (.08, .11), (.16, .08), (.17, .001)], 'STONE', T((cos(a) * .24, sin(a) * .24, 0)) @ up, 8)
        s.tube([(cos(a + 1) * .10, sin(a + 1) * .10, .05), (cos(a + 1) * .62, sin(a + 1) * .62, .05)], .03, 'TWIG', n=6)
    s.turned([(.16, .06), (.20, .17), (.32, .23), (.42, .19), (.47, .14), (.51, .17), (.50, .15), (.42, .12)], 'POT', up, 18, False)
    for x, y, h in ((.75, .25, .8), (.95, -.1, 1.1)):
        s.turned([(0, .06), (.05 * h, .15 * h), (.22 * h, .21 * h), (.34 * h, .15 * h), (.38 * h, .10 * h), (.42 * h, .13 * h), (.40 * h, .09 * h)], 'POT', T((x, y, 0)) @ up, 16, False)
    out['hearth'] = s.done('Hearth', 'I', 'Hearth with clay pots. Its place is imagined.')
    s = S()                                                         # mortar with pestle, stool
    s.turned([(0, .17), (.06, .16), (.16, .10), (.30, .14), (.52, .20), (.52, .16), (.36, .11), (.34, .001)], 'OAK', up, 18, False)
    s.tube([(.04, 0, .36), (.24, .05, 1.35)], [.035, .028], 'TWIG', n=8)
    s.slab([(.6, .22), (.95, .22), (.95, .27), (.6, .27)], -.13, .13, 'OAK')
    for x in (.66, .89):
        s.slab([(x - .03, 0), (x + .03, 0), (x + .03, .22), (x - .03, .22)], -.10, .10, 'OAK')
    out['mortar'] = s.done('Mortar and pestle', 'I', 'Mortar for pounding grain. Its place is imagined.')
    s = S()                                                         # small market shade with baskets
    for x in (-1.25, 1.25):
        for y in (-.9, .9):
            s.tube([(x, y, -.3), (x * .97, y * .97, 1.95 + .15 * (y > 0))], [.04, .03], 'TWIG', n=6)
    n = 8
    s.rings([[(-1.6 + 3.2 * i / n, y, 1.98 + .10 * (y > 0) + .022 * sin(i * 2.1 + y) - h) for i in range(n + 1)] for y, h in ((-1.25, .0), (0, .05), (1.25, 0), (1.25, .13), (0, .17), (-1.25, .13))], 'THATCH', closed=False, ends=False)
    s.slab([(-1.1, 0), (1.1, 0), (1.1, .03), (-1.1, .03)], -.7, .5, 'MAT')
    for k, (x, y) in enumerate(((-.75, -.3), (-.2, -.35), (.35, -.28), (.8, -.3), (-.45, .15), (.15, .18))):
        s.turned([(.02, .16), (.16, .23), (.17, .21), (.10, .12), (.17, .10), (.20, .001)], 'MAT', T((x, y, .02)) @ up, 14)
        for j in range(6):
            a = j * 2.4
            s.turned([(0, .02), (.04, .055), (.09, .045), (.11, .004)], ('POT', 'LEAF_DRY', 'MAT')[k % 3], T((x + cos(a) * .09, y + sin(a) * .09, .15)) @ up, 7)
    out['stall'] = s.done('Shade with baskets', 'I', 'Goods under a shade of mats by the path to the gate. The place is imagined.')
    return out


def add(F, folk=None):
    import bpy

    import render
    from town import inside
    F.PAINTS.update(MORE)
    light, rng, things = F.LIGHT > 1, Random(1774), shapes(F)
    ring = LINES['town_extent_partial']
    solid = [(o.matrix_world.inverted(), [max(abs(v.co[k]) for v in o.data.vertices) for k in (0, 1)]) for o in F.layer().objects if o.name.startswith(('House', 'Canoe', 'Bridge', 'Folk', 'Guard'))]
    from mathutils import Vector
    grid = {}
    for inv, (a, b) in solid:
        c, r = inv.inverted().translation * 7, hypot(a, b) * 7
        if r > 15:
            continue
        for i in range(int((c.x - r) // 6), int((c.x + r) // 6) + 1):
            for j in range(int((c.y - r) // 6), int((c.y + r) // 6) + 1):
                grid.setdefault((i, j), []).append((inv, a, b))

    def free(x, y, room=.3):
        if people.STILL and not people.way_clear(x, y, 2.6):
            return False
        if -77.5 < x < 77 and render.OUTER_Y - 1.2 < y < 47 or y > render.OUTER_Y - 4 and 40 < x < 77 and y < 0:      # the castle
            return False
        p = Vector((x, y, 0)) / 7
        for inv, a, b in grid.get((int(x // 6), int(y // 6)), ()):
            q = inv @ p
            if abs(q.x) < a + room / 7 and abs(q.y) < b + room / 7:
                return False
        return True

    count = {}

    def put(kind, x, y, s=1, turn=None, sink=0):
        F.stand(things[kind], x, y, render.ground(x, y) - sink, rng.uniform(0, 2 * pi) if turn is None else turn, s=s, name=things[kind].name)
        count[kind.rstrip('0123456789')] = count.get(kind.rstrip('0123456789'), 0) + 1

    from mathutils import noise
    thick = lambda x, y: .5 + .5 * noise.noise(Vector((x / 21, y / 21, 7))) + .25 * noise.noise(Vector((x / 6, y / 6, 3)))
    k = .7 if light else 3.2
    for box, many in (((-80, -76, 92, -31), 520), ((-165, -110, -100, 70), 420), ((-420, -170, -160, 170), 900), ((-110, -430, 90, -76), 420)):
        n = tries = 0
        while n < many * k and tries < many * 60:                   # grass and bushes, thinner where people walk
            tries += 1
            x, y = rng.uniform(box[0], box[2]), rng.uniform(box[1], box[3])
            t = worn(x, y)
            if thick(x, y) < .52 + .35 * t or t > .72 or inland(x, y) < 5 + 4 * rng.random() or not free(x, y):
                continue
            far = box[0] < -160
            if rng.random() < (.62 if far else .10) and t < .3:
                put('bush%d' % rng.randrange(4), x, y, rng.uniform(.6, 1.7 if far else 1.2), sink=.05)
            else:
                for _ in range(1 if light else 5):
                    u, v = x + rng.gauss(0, .5), y + rng.gauss(0, .5)
                    if free(u, v) and inland(u, v) > 4:
                        put('grass%d' % rng.randrange(4), u, v, rng.uniform(.7, 1.3) * (1.5 if far else 1) * (1.3 if light else 1))
            n += 1
    n = 0
    while n < (180 if light else 1100):                             # stones, more of them beside the paths
        pts, wide = rng.choice(PATHS)
        i = rng.randrange(len(pts) - 1)
        t = rng.random()
        x, y = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t + rng.gauss(0, 4), pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t + rng.gauss(0, 4)
        if inland(x, y) > 2 and free(x, y, 0) and away(pts, x, y) > wide * .4:
            put('stone%d' % rng.randrange(4), x, y, rng.uniform(.35, 1.3) * (1.6 if rng.random() < .1 else 1), sink=.01)
        n += 1
    for x, y, m in ((-34, -47, 5), (58, -58, 4), (-156, -26, 6), (-232, -36, 5), (-70, -110, 3), (30, -120, 3), (-95, -150, 3)):
        for _ in range(m):
            u, v = x + rng.gauss(0, 3), y + rng.gauss(0, 3)
            if free(u, v, .5) and inland(u, v) > 3:
                put('goat%d' % rng.randrange(3), u, v, rng.uniform(.8, 1.1))
    n = tries = 0
    while n < 75 and tries < 9000:                                  # by the houses
        tries += 1
        x, y = rng.uniform(-95, 62), rng.uniform(-330, -42)
        if not inside(ring, x, y) or not free(x, y, 1.0) or any(away(p, x, y) < w * .5 + .4 for p, w in PATHS):
            continue
        what = rng.choices(('hearth', 'mortar', 'hen', 'fish'), (3, 3, 7, 1))[0]
        for _ in range(4 if what == 'hen' else 1):
            u, v = (x + rng.gauss(0, .9), y + rng.gauss(0, .9)) if what == 'hen' else (x, y)
            if free(u, v, .2):
                put(what + ('%d' % rng.randrange(2) if what == 'hen' else ''), u, v)
        n += 1
    for y in (-62, -50, -40, -24, -10, 4, 18):                      # nets and fish above the canoes
        x = next((x for x in (78.6, 79.6, 80.6, 82, 83.5) if inland(x, y) > 4 and free(x, y - 2, .5) and free(x, y, .5) and free(x, y + 2, .5)), None)
        if x:
            put('net', x, y, turn=pi / 2 + rng.uniform(-.12, .12))
        x = next((x for x in (79, 80, 81, 82, 83) if inland(x, y + 5) > 4 and free(x, y + 5, .9)), None)
        if x:
            put('fish', x, y + 5, turn=rng.uniform(0, 3))
    for x, y, a in ((19, -46.5, 10), (24, -47.6, 14), (30, -49.6, 22), (-12, -44.5, -4)):
        if free(x, y, 1.2):
            put('stall', x, y, turn=radians(a))
    print('life:', count, flush=True)


if __name__ == '__main__':
    picture()
