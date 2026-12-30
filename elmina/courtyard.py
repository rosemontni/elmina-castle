"""Things in the Great Court and the Service Yard of the 1770s (owner: Claude). Called by furnish.py.
Places after the ground plan (VEL0779A) and the plan of the service yard (VEL0779C), both of 1774, read on the frame of plan.py to about 1 m.
Shapes and sizes are imagined, except where the note of a thing says otherwise. Nothing is added in or near the places of confinement."""
from math import cos, pi, radians, sin
from random import Random

import bpy
from mathutils import Matrix, Vector

from plan import DOVECOTE, KEEP, YARD, YARD_WELL

T, R = Matrix.Translation, Matrix.Rotation
MORE = {  # added to the paints of furnish.py
    'TILE': ((.090, .022, .016), (.175, .042, .028), 0, .85, 4, 1, .4), 'BRICK': ((.210, .100, .060), (.330, .170, .105), 0, .95, 6, 1, .5), 'PLANK': ((.210, .140, .080), (.360, .260, .160), 0, .8, 5, .06, .4),
    'SOOT': ((.010, .010, .010), (.045, .040, .036), 0, 1, 4, 1, .3), 'COAL': ((.006, .006, .007), (.022, .021, .021), 0, .7, 14, 1, 1), 'CANVAS': ((.300, .255, .180), (.440, .390, .290), 0, .95, 12, 1, .5),
    'COPPER': ((.180, .065, .030), (.380, .160, .080), .8, .4, 3, 1, .1), 'CLAY': ((.220, .105, .055), (.350, .185, .100), 0, .8, 4, 1, .2), 'GREY': ((.090, .080, .066), (.210, .185, .150), 0, .9, 5, .1, .5), 'WATER': ((.010, .014, .014), (.014, .020, .020), 0, .08, 1, 1, 0)}


def shapes(F):
    S, up = F.Shape, R(-pi / 2, 4, 'Y')                              # `up` stands a lathe along x on its end

    def box(s, x0, x1, y0, y1, z0, z1, mat, at=Matrix()):
        s.slab([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, mat, at)

    def cask(s, at, h=.86, r=.31, head='PLANK'):
        rows = [(h * t, r * (.80 + .20 * sin(pi * t))) for t in (0, .12, .25, .5, .75, .88, 1)]
        s.turned(rows, 'OAK', at @ up, 20, False)
        for z in (.03, h - .03):
            s.turned([(z - .001, r * .80), (z + .001, r * .80)], head, at @ up, 20)
        for t in (.05, .24, .76, .95):
            q = r * (.80 + .20 * sin(pi * t)) + .006
            s.turned([(h * t - .02, q), (h * t + .02, q)], 'STRAP', at @ up, 20, False)

    def jar(s, at, h=.5):
        s.turned([(0, .001), (0, h * .22), (h * .3, h * .40), (h * .6, h * .42), (h * .85, h * .22), (h * .93, h * .16), (h, h * .20), (h * .97, h * .13), (h * .8, .001)], 'CLAY', at @ up, 18, False)

    def bucket(s, at):
        s.turned([(0, .001), (0, .13), (.27, .165), (.27, .145), (.05, .115)], 'OAK', at @ up, 16)
        for z, q in ((.05, .142), (.22, .165)):
            s.turned([(z - .014, q), (z + .014, q + .003)], 'STRAP', at @ up, 16, False)
        s.tube([(.155 * cos(pi * k / 8), 0, .27 + .17 * sin(pi * k / 8)) for k in range(9)], .008, 'ROPE', at, 5)

    out, rng = {}, Random(24)

    s = S()                                                         # square kerb with a dark shaft, a frame over it
    for a, b, c, d in ((-.7, .7, -.7, -.45), (-.7, .7, .45, .7), (-.7, -.45, -.45, .45), (.45, .7, -.45, .45)):
        box(s, a, b, c, d, -.1, .78, 'LIME')
        box(s, a - (.05 if a < 0 and b < 0 or b - a > 1 else 0), b + (.05 if b > 0 and a > 0 or b - a > 1 else 0), c - (.05 if c < -.6 else 0), d + (.05 if d > .6 else 0), .78, .86, 'GREY')
    box(s, -.45, .45, -.45, .45, -.1, .12, 'WATER')
    out['well'] = s, 'Well 24', 'E', 'Well over a cistern for rainwater: number 24 on the plan of 1774, at this place. Its height is imagined.'

    s = S()
    for e in (-1, 1):
        box(s, e * .82 - .06, e * .82 + .06, -.06, .06, -.05, 2.15, 'OAK')
    box(s, -1.0, 1.0, -.07, .07, 2.15, 2.29, 'OAK')
    s.turned([(-.045, .13), (-.03, .15), (-.015, .12), (.015, .12), (.03, .15), (.045, .13)], 'OAK', T((0, 0, 1.92)) @ R(pi / 2, 4, 'Z'), 18)
    box(s, -.02, .02, -.02, .02, 1.95, 2.16, 'STRAP')
    s.tube([(.13, 0, 1.92), (.13, 0, 1.3)], .012, 'ROPE', n=6)
    s.tube([(-.13, 0, 1.92), (-.16, 0, 1.2), (-.62, 0, .95), (-.80, .0, 1.05)], .012, 'ROPE', n=6)
    bucket(s, T((.13, 0, .86)))
    bucket(s, T((.35, -1.1, 0)) @ R(.8, 4, 'Z'))
    out['frame'] = s, 'Well frame', 'I', 'Frame, pulley and bucket over the well. Wells stood here in 1774; the frame is imagined.'

    # common kitchen: two side walls, open front on two posts, roof leaning on the court block, x 0 to 6.5, y 0 to 2.7
    s, W, D = S(), 6.5, 2.7
    for x in (0, W - .4):
        s.slab([(0, -.1), (D, -.1), (D, 2.45), (0, 3.45)], -x - .4, -x, 'LIME', R(pi / 2, 4, 'Z'))
    for x in (2.2, 4.2):
        box(s, x - .16, x + .16, D - .36, D - .04, -.1, 2.42, 'LIME')
    box(s, 0, W, D - .32, D - .08, 2.40, 2.58, 'OAK')
    a = radians(20.3)
    slope = Matrix.Translation((0, 0, 3.62)) @ R(-a, 4, 'X')
    box(s, -.25, W + .25, .02, D / cos(a) + .35, -.06, 0, 'PLANK', slope)
    n = 34 if F.LIGHT == 1 else 17
    for k in range(n):                                              # tiles in rows
        x, w = -.25 + (W + .5) * k / n, (W + .5) / n
        s.rings([[(x, y, .005), (x + w * .5, y, w * .42), (x + w, y, .005)] for y in (.02, D / cos(a) + .42)], 'TILE', slope, False, False)
    box(s, .6, 4.4, .0, .85, -.1, .72, 'BRICK')                       # hearth with three fires
    for x in (1.2, 2.45, 3.7):
        box(s, x - .22, x + .22, .84, .858, .06, .46, 'SOOT')
        s.turned([(0, .001), (.02, .16), (.10, .235), (.24, .25), (.34, .215), (.37, .235), (.36, .20), (.22, .20), (.2, .001)], 'IRON' if x != 2.45 else 'COPPER', T((x, .45, .73)) @ up, 20, False)
    box(s, 1.9, 3.0, .0, .62, 2.3, 4.85, 'BRICK')
    box(s, 1.82, 3.08, -.0, .70, 4.62, 4.75, 'BRICK')
    box(s, 2.1, 2.8, .1, .52, 4.85, 4.87, 'SOOT')
    box(s, 1.2, 3.7, .0, .06, .74, 2.5, 'SOOT')
    for x in (4.95, 5.8):                                           # table
        for y in (.3, .8):
            box(s, x - .04, x + .04, y - .04, y + .04, 0, .74, 'OAK')
    box(s, 4.8, 5.95, .2, .9, .74, .79, 'PLANK')
    for p, h in (((5.1, .5, .79), .26), ((5.55, .45, .79), .32), ((4.75, 1.6, 0), .55), ((5.35, 1.35, 0), .62)):
        jar(s, T(p), h)
    out['kitchen'] = s, 'Kitchen', 'E', 'Common kitchen: number 25 on the plan of 1774, a shelter against this wall with two pillars in front. It stands 3 m nearer to the sea than on the plan, because a stair of the building fills its place here. Roof, hearth and pots are imagined.'

    s = S()                                                         # firewood
    for lv in range(5):
        for k in range(9 - lv % 2):
            q = rng.uniform(.05, .075)
            s.turned([(-.5 + rng.uniform(-.05, .05), q), (.5 + rng.uniform(-.05, .05), q * .9)], 'GREY', T((0, -.55 + .135 * k + (lv % 2) * .067, .07 + lv * .118)), 8)
    out['wood'] = s, 'Stock firewood', 'I', 'Firewood for the kitchen. People enslaved by the company carried firewood and goods; this pile is imagined.'

    ABOUT = 'Casks. Brandy and rum came in casks and were kept in stores under the rooms around the court (records of 1715). This group is imagined.'
    s = S()
    for x, y in ((0, 0), (.68, .06), (.30, .62), (.98, .68)):
        cask(s, T((x, y, 0)))
    cask(s, T((.5, .35, .86)))
    out['casks'] = s, 'Stock casks', 'W', ABOUT
    s = S()
    for k in range(3):
        cask(s, T((0, .66 * k, .31)) @ R(pi / 2, 4, 'Y') @ T((0, 0, -.43)))
    box(s, -.36, -.26, -.4, 1.75, 0, .07, 'OAK')
    box(s, .26, .36, -.4, 1.75, 0, .07, 'OAK')
    out['row'] = s, 'Stock casks lying', 'W', ABOUT
    s = S()
    for x, y, z, w, d, h in ((0, 0, 0, .95, .62, .46), (.05, .72, 0, .9, .6, .44), (.02, .3, .46, .92, .62, .45)):
        rows = [[(x + (w / 2) * c * f, y + (d / 2) * e * f, z + h * t) for c, e in ((-1, -.8), (-.86, -1), (0, -1.05), (.86, -1), (1, -.8), (1, .8), (.86, 1), (0, 1.05), (-.86, 1), (-1, .8))] for t, f in ((0, .93), (.12, 1), (.5, 1.035), (.88, 1), (1, .92))]
        s.rings(rows, 'CANVAS')
        for u in (-.28, .28):
            s.slab([(x + u - .012, z - .004), (x + u + .012, z - .004), (x + u + .012, z + h + .012), (x + u - .012, z + h + .012)], y - d * .545, y + d * .545, 'ROPE')
    out['bales'] = s, 'Stock bales', 'W', 'Bales of cloth, the largest part of the goods that the company brought to the coast (records of 1715). This group is imagined.'
    s = S()
    for k in range(16):
        lv, i = k // 6, k % 6
        box(s, -1.3 + rng.uniform(-.1, .1), 1.3 + rng.uniform(-.1, .1), -.24 + .08 * i + lv * .03, -.185 + .08 * i + lv * .03, .06 + lv * .024, .082 + lv * .024, 'IRON')
    for x in (-.8, .8):
        box(s, x - .05, x + .05, -.32, .36, 0, .06, 'OAK')
    out['iron'] = s, 'Stock iron bars', 'W', 'Iron bars, brought as goods for trade (records of 1715). This stack is imagined.'

    s = S()                                                         # sawn planks with laths between
    for lv in range(7):
        for k in range(4):
            e = rng.uniform(-.12, .12)
            box(s, -2.1 + e, 2.1 + e, -.62 + k * .315, -.33 + k * .315, .10 + lv * .068, .142 + lv * .068, 'PLANK')
        for x in (-1.5, 0, 1.5):
            box(s, x - .02, x + .02, -.62, .62, .142 + lv * .068, .168 + lv * .068, 'GREY')
    for x in (-1.5, 0, 1.5):
        box(s, x - .06, x + .06, -.66, .66, 0, .10, 'OAK')
    out['planks'] = s, 'Stock planks', 'E', 'Sawn planks. Planks and beams lay by the carpenter’s shop in the records of 1715, and people enslaved by the company sawed them. This stack is imagined.'
    s = S()                                                         # beam on high trestles, half sawn
    for x in (-1.5, 1.5):
        for e in (-1, 1):
            for f in (-.32, .32):
                s.tube([(x + f, e * .62, 0), (x + f * .15, e * .10, 1.52)], .05, 'OAK', n=6)
        box(s, x - .16, x + .16, -.42, .42, .62, .70, 'OAK')
        box(s, x - .10, x + .10, -.36, .36, 1.46, 1.58, 'OAK')
    box(s, -2.4, 2.4, -.17, -.004, 1.58, 1.90, 'PLANK')
    box(s, -2.4, 2.4, .004, .17, 1.58, 1.90, 'PLANK')
    box(s, .62, .80, -.0025, .0025, .95, 2.65, 'IRON')
    for z in (.95, 2.65):
        s.tube([(.71, -.26, z), (.71, .26, z)], .018, 'OAK', n=6)
    s.rings([[(.5 + .42 * q * cos(2 * pi * k / 12), .46 * q * sin(2 * pi * k / 12), h) for k in range(12)] for q, h in ((1.5, 0), (.9, .05), (.2, .12))], 'PLANK')
    out['saw'] = s, 'Stock saw trestle', 'I', 'A beam on trestles with a long saw for two. Timber was sawn in the castle by people enslaved by the company (records of 1715); the tools are imagined.'
    s = S()
    for k, (y, z) in enumerate(((-.42, .12), (-.14, .12), (.14, .12), (.42, .12), (-.28, .37), (0, .37), (.28, .37))):
        box(s, -2.7 + rng.uniform(-.2, .2), 2.7 + rng.uniform(-.2, .2), y - .125, y + .125, z, z + .24, 'OAK')
    for x in (-1.8, 1.8):
        box(s, x - .07, x + .07, -.6, .6, 0, .12, 'GREY')
    out['beams'] = s, 'Stock beams', 'E', 'Beams for repairs. The records of 1715 name rotten floors and leaking roofs. This stack is imagined.'
    s = S()
    for lv in range(3):
        for i in range(12 - lv):
            for j in range(3 if lv < 2 else 2):
                x, y = -.66 + (i + lv * .5) * .115, -.45 + j * .42
                s.rings([[(x + .02 * cos(g) + .0, y - .17 * cos(g), lv * .30 + zz) for g in (0, pi / 4, pi / 2, 3 * pi / 4, pi)] + [(x + .014 + .02 * cos(g), y - .17 * cos(g), lv * .30 + zz) for g in (pi, 3 * pi / 4, pi / 2, pi / 4, 0)] for zz in (0, .29)], 'TILE')
    out['tiles'] = s, 'Stock roof tiles', 'I', 'Roof tiles for repairs. Leaking roofs are recorded in 1645 and 1715; this stack is imagined.'
    s = S()                                                         # heap of lime with a trough
    for name, mat, f, c in (('l', 'LIME', 1, (0, 0)), ):
        rows = []
        for t in (0, .25, .5, .75, .93, 1):
            r = (1 - t) ** .8 * 1.05 + .02
            rows.append([(c[0] + r * (1 + .10 * sin(3 * g + 1) + .05 * sin(7 * g)) * cos(g), c[1] + r * (1 + .1 * sin(2 * g)) * sin(g), .68 * f * t - .02) for g in (2 * pi * k / 24 for k in range(24))])
        s.rings(rows, mat)
    box(s, 1.25, 2.55, -.40, -.36, 0, .26, 'GREY'); box(s, 1.25, 2.55, .36, .40, 0, .26, 'GREY'); box(s, 1.25, 1.29, -.36, .36, 0, .26, 'GREY'); box(s, 2.51, 2.55, -.36, .36, 0, .26, 'GREY'); box(s, 1.29, 2.51, -.36, .36, .02, .15, 'LIME')
    out['lime'] = s, 'Stock lime', 'W', 'Lime for plaster and whitewash. A lime kiln in the service yard is recorded; the heap and its place are imagined.'
    s, rows = S(), []
    for t in (0, .3, .6, .85, 1):
        q = (1 - t) ** .75 * 1.0 + .03
        rows.append([(q * (1 + .12 * sin(3 * g) + .07 * sin(8 * g + 1)) * cos(g), q * .8 * (1 + .1 * sin(5 * g)) * sin(g), .55 * t - .02) for g in (2 * pi * k / 26 for k in range(26))])
    s.rings(rows, 'COAL')
    out['coal'] = s, 'Stock coal', 'W', 'Coal for the forge. A coal shed in the service yard is recorded in this century; the heap is imagined.'
    s = S()                                                         # anvil on its block, trough for cooling
    s.turned([(0, .30), (.05, .29), (.55, .27)], 'OAK', up, 18)
    s.slab([(-.16, .55), (.16, .55), (.10, .62), (.09, .72), (.20, .76), (.20, .86), (-.20, .86), (-.42, .83), (-.20, .76), (-.09, .72), (-.10, .62)], -.065, .065, 'IRON')
    s.tube([(-.05, .02, .885), (.30, .10, .885)], .014, 'OAK', n=6)
    box(s, -.12, -.02, -.03, .04, .862, .912, 'IRON')
    for e in (0,):
        box(s, .62, 1.32, -.24, .24, 0, .38, 'OAK'); box(s, .67, 1.27, -.19, .19, .38, .384, 'WATER')
    out['anvil'] = s, 'Stock anvil', 'I', 'Anvil and water trough by the smith’s shop, which the plan of 1774 shows here with two hearths. Four smiths worked at the castle in 1715. These tools are imagined.'
    s = S()
    for x, y, h in ((0, 0, 4), ):                                    # chimney over a hearth of the forge
        box(s, -.5, .5, -.45, .45, 0, 1.9, 'BRICK'); box(s, -.58, .58, -.53, .53, 1.62, 1.78, 'BRICK'); box(s, -.32, .32, -.28, .28, 1.9, 1.915, 'SOOT'); box(s, -.505, .505, -.455, .455, 1.80, 1.905, 'SOOT')
    out['chimney'] = s, 'Forge chimney', 'E', 'Chimney over a hearth of the smith’s shop: numbers 9 and 10 on the plan of the yard, 1774. Its height is imagined.'
    s = S()                                                         # cooper: staves leaning in a ring, hoops, a shaving bench
    for k in range(18):
        g = 2 * pi * k / 18
        s.slab([(-.05, 0), (.05, 0), (.062, .5), (.05, 1.0), (-.05, 1.0), (-.062, .5)], -.012, .012, 'PLANK', T((.31 * cos(g), .31 * sin(g), 0)) @ R(g + pi / 2, 4, 'Z') @ R(radians(4), 4, 'X'))
    for z, q in ((.16, .335), (.62, .32)):
        s.turned([(z - .02, q), (z + .02, q)], 'STRAP', up, 24, False)
    for k in range(5):
        s.tube([(1.0 + .33 * cos(2 * pi * i / 20), .1 + .33 * sin(2 * pi * i / 20), .02 + .028 * k) for i in range(21)], .012, 'STRAP', n=5)
    for k in range(14):
        e = rng.uniform(-.05, .05)
        box(s, -1.55 + e, -.65 + e, -.35 + (k % 7) * .10, -.265 + (k % 7) * .10, .0 + .035 * (k // 7), .03 + .035 * (k // 7), 'PLANK')
    out['cooper'] = s, 'Stock cooper', 'I', 'A cask being made, hoops and staves, by the cooper’s shop on the plan of 1774. Three coopers worked at the castle in 1715. The things are imagined.'
    s = S()                                                         # sentry box
    for a, b, c, d in ((-.5, -.44, -.5, .5), (-.44, .5, -.5, -.44), (-.44, .5, .44, .5)):
        box(s, a, b, c, d, 0, 2.15, 'GREY')
    box(s, .44, .5, -.44, -.36, 0, 2.15, 'GREY'); box(s, .44, .5, .36, .44, 0, 2.15, 'GREY'); box(s, .44, .5, -.36, .36, 1.95, 2.15, 'GREY'); box(s, -.44, .44, -.44, .44, 0, .06, 'PLANK')
    s.rings([[(-.6, -.6, 2.13), (.6, -.6, 2.13), (.6, .6, 2.13), (-.6, .6, 2.13)], [(-.02, -.02, 2.62), (.02, -.02, 2.62), (.02, .02, 2.62), (-.02, .02, 2.62)]], 'PLANK')
    out['box'] = s, 'Sentry box', 'E', 'Sentry box. The plan of 1774 names one on the General’s Battery and one on the Church Battery. The exact place and the shape are imagined.'
    s = S()
    for a in (.4, 2.5, 4.6):                                         # pot on three stones over a small fire
        s.turned([(0, .001), (.0, .10), (.12, .11), (.20, .07), (.21, .001)], 'GREY', T((.23 * cos(a), .23 * sin(a), 0)) @ up, 9)
    s.turned([(.18, .001), (.18, .10), (.24, .20), (.36, .255), (.47, .225), (.52, .20), (.545, .225), (.535, .205), (.50, .19), (.44, .001)], 'CLAY', up, 24, False)
    for k in range(5):
        a = k * 1.25
        s.tube([(.06 * cos(a), .06 * sin(a), .07), (.52 * cos(a), .52 * sin(a), .035)], .026, 'SOOT')
    s.turned([(0, .30), (.02, .22), (.05, .001)], 'COAL', up, 12, False)
    out['pot'] = s, 'Stock pot', 'E', 'Pot for the captives’ millet. By an instruction of 5 December 1710, women ground and boiled it on the Kattenplaats (Postma 1970, p. 271), a name that a plan of 1774 gives to this yard. The pot and its place are imagined.'
    s = S()
    box(s, -.95, .95, -.17, .17, .42, .47, 'PLANK')
    for x in (-.75, .75):
        box(s, x - .035, x + .035, -.14, .14, 0, .42, 'OAK')
    out['bench'] = s, 'Stock bench', 'I', 'Bench by the main guard, imagined.'
    return out


# what, x, y, height to look for the floor from, turn in degrees
PLACES = [
    ('pot', -46.62, -1.36, YARD + 1, 0),
    ('well', 48.0, 5.2, 1, 0), ('frame', 48.0, 5.2, 1, 0), ('kitchen', 43.9, KEEP[3] + .02, 1, 0), ('wood', 51.2, 14.9, 1, 90),
    ('casks', 31.0, 12.7, 1, 0), ('bales', 31.7, 7.3, 1, 90), ('iron', 30.7, 4.7, 1, 90), ('row', 24.2, 20.9, 1, 90), ('casks', 23.2, .8, 1, 0), ('planks', 41.5, 21.0, 1, 0), ('bench', 13.2, .45, 1, 0),
    ('frame', YARD_WELL[0], YARD_WELL[1], YARD + 1, 0), ('anvil', -61.5, 15.6, YARD + 1, 20), ('coal', -61.4, 10.4, YARD + 1, 80), ('chimney', -67.8, 11.2, 3, 0), ('chimney', -67.8, 18.4, 3, 0),
    ('cooper', -48.3, 17.6, YARD + 1, 42), ('casks', -51.4, 14.6, YARD + 1, 40), ('saw', -44.2, 10.2, YARD + 1, 90), ('planks', -42.0, 15.6, YARD + 1, 90), ('beams', -42.0, 4.6, YARD + 1, 90),
    ('tiles', -60.9, 6.6, YARD + 1, 90), ('lime', -58.4, -6.6, YARD + 1, 10), ('box', -43.6, -17.0, 7, 55)]
FOLK = [(3, 21.5, 11.5, 1, 0), (6, 45.7, 7.0, 1, 200), (5, 46.7, 17.6, 1, 60), (1, -46.6, 12.6, YARD + 1, 200), (3, -47.6, 3.2, YARD + 1, 100), (2, -56.0, 12.2, YARD + 1, 160)]
GUARDS = [('Guard 2', 11.4, 1.2, 1, 100), ('Guard 1', -42.0, -15.2, 7, 235)]


def add(F):
    F.PAINTS.update(MORE)
    made, sc = {}, bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()

    def floor(x, y, z):
        hit, p, _, _, o, _ = sc.ray_cast(dg, Vector((x, y, z)) / 7, Vector((0, 0, -1)), distance=6 / 7)
        if not hit:
            raise SystemExit('no floor at %s' % ((x, y, z),))
        return p.z * 7

    import people
    spots = [(k, x, y, floor(x, y, z), a) for k, x, y, z, a in PLACES if k != 'pot' or people.WORK]
    folk = [(k, x, y, floor(x, y, z), a) for k, x, y, z, a in FOLK + GUARDS]
    what = shapes(F)
    for k, x, y, z, a in spots:
        if k not in made:
            s, name, mark, about = what[k]
            made[k] = s.done(name, mark, about, 30)
        F.stand(made[k], x, y, z + (.8 if (k, x) == ('frame', YARD_WELL[0]) and z < YARD - .3 else 0), radians(a))
        print('court %-8s %7.1f %6.1f floor %.2f' % (k, x, y, z))
    for k, x, y, z, a in folk:
        me = bpy.data.meshes.get('Folk %d' % k if isinstance(k, int) else k)
        if me:
            F.stand(me, x, y, z, radians(a) + pi / 2, name='Folk' if isinstance(k, int) else 'Guard')
