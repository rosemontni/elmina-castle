"""Furniture of the rooms in the 1770s (owner: Claude). Called by furnish.py.
No list of the furniture survives from those years. The uses of the rooms come from the key of the ground plan of 1774; almost every piece is imagined.
The places of confinement (beneath 31 and 33, and 53) stay bare: nothing is placed in them."""
from math import cos, pi, radians, sin
from random import Random

import bpy
from mathutils import Matrix, Vector

from plan import FIRST, SECOND

T, R = Matrix.Translation, Matrix.Rotation
MORE = {
    'LINEN': ((.42, .39, .32), (.60, .57, .49), 0, .95, 5, 1, .4), 'WOOLBLUE': ((.030, .042, .070), (.060, .080, .120), 0, 1, 12, 1, .5), 'WOOLBROWN': ((.090, .058, .036), (.160, .110, .070), 0, 1, 12, 1, .5),
    'DAMASK': ((.075, .008, .010), (.150, .018, .018), 0, .6, 9, 1, .3), 'CARPET': ((.060, .012, .010), (.150, .050, .028), 0, 1, 14, 1, .5), 'WALNUT': ((.050, .024, .012), (.120, .062, .030), 0, .45, 4, .1, .2),
    'BOOK': ((.120, .070, .035), (.260, .170, .095), 0, .7, 8, 1, .2), 'PAPER': ((.55, .50, .39), (.66, .61, .50), 0, .9, 6, 1, .1), 'BRASS': ((.180, .105, .030), (.400, .260, .085), .85, .35, 5, 1, .1),
    'STEEL': ((.09, .09, .09), (.22, .22, .21), .8, .4, 6, 1, .1), 'IVORY': ((.40, .34, .23), (.58, .52, .39), 0, .5, 3, .2, .2), 'GILT': ((.120, .070, .022), (.300, .190, .065), .5, .5, 10, 1, .6), 'GLASS': ((.05, .07, .055), (.08, .11, .08), 0, .15, 3, 1, 0)}
NOFIND = ' No list of the furniture survives; this piece is imagined.'


def shapes(F):
    S, up, rng = F.Shape, R(-pi / 2, 4, 'Y'), Random(31)

    def box(s, x0, x1, y0, y1, z0, z1, mat, at=Matrix()):
        s.slab([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, mat, at)

    def soft(s, x0, x1, y0, y1, z0, z1, mat, at=Matrix()):
        """Box with rounded edges, for bedding."""
        e = min(.05, (z1 - z0) * .4)
        ring = lambda i, z: [(x0 + i, y0 + i + e, z), (x0 + i + e, y0 + i, z), (x1 - i - e, y0 + i, z), (x1 - i, y0 + i + e, z), (x1 - i, y1 - i - e, z), (x1 - i - e, y1 - i, z), (x0 + i + e, y1 - i, z), (x0 + i, y1 - i - e, z)]
        s.rings([ring(e * .6, z0), ring(0, z0 + e), ring(0, z1 - e), ring(e * .8, z1)], mat, at)

    def bed(s, z, blanket, at=Matrix()):
        """Straw mattress, pillow and blanket on boards, 1.9 by .75, head at +x."""
        box(s, -.95, .95, -.40, .40, z, z + .03, 'PLANK', at)
        box(s, -.97, .97, -.42, -.385, z - .06, z + .12, 'OAK', at)
        soft(s, -.92, .92, -.37, .37, z + .03, z + .14, 'LINEN', at)
        soft(s, .60, .90, -.28, .28, z + .13, z + .23, 'LINEN', at)
        soft(s, -.93, .42, -.385, .385, z + .12, z + .175, blanket, at)

    def musket(s, at, bayonet=False):
        s.slab([(0, .0), (.02, -.055), (.33, -.03), (.42, .0), (1.05, .008), (1.05, .035), (.42, .042), (.33, .035), (.02, .065)], -.02, .02, 'WALNUT', at)
        s.tube([(.40, 0, .05), (1.46, 0, .05)], .011, 'STEEL', at, 6)
        box(s, .36, .50, .02, .028, .0, .045, 'STEEL', at)

    def chest(s, w=.9, d=.45, h=.45, mat='PLANK'):
        box(s, -w / 2, w / 2, -d / 2, d / 2, .03, h, mat)
        box(s, -w / 2 - .015, w / 2 + .015, -d / 2 - .015, d / 2 + .015, h, h + .045, mat)
        for x in (-w * .3, w * .3):
            box(s, x - .02, x + .02, -d / 2 - .021, d / 2 + .021, .02, h + .05, 'STRAP')
        box(s, -.05, .05, -d / 2 - .025, -d / 2, h - .14, h - .02, 'STRAP')

    def table(s, L, w, h=.75, mat='OAK', top='PLANK'):
        for x in (-L / 2 + .12, L / 2 - .12):
            for y in (-w / 2 + .10, w / 2 - .10):
                box(s, x - .04, x + .04, y - .04, y + .04, 0, h - .04, mat)
            box(s, x - .025, x + .025, -w / 2 + .10, w / 2 - .10, .12, .18, mat)
        box(s, -L / 2 + .12, L / 2 - .12, -.025, .025, .12, .18, mat)
        box(s, -L / 2, L / 2, -w / 2, w / 2, h - .04, h, top)

    def candle(s, x, y, z):
        s.turned([(0, .06), (.012, .055), (.03, .012), (.14, .014), (.15, .035), (.165, .014)], 'BRASS', T((x, y, z)) @ up, 14)
        s.turned([(.165, .011), (.29, .011)], 'PAPER', T((x, y, z)) @ up, 10)

    def chair(s, at=Matrix(), seat='WALNUT'):
        for x in (-.2, .2):
            box(s, x - .02, x + .02, -.22, -.18, 0, .46, 'WALNUT', at)
            box(s, x - .02, x + .02, .18, .22, 0, 1.08, 'WALNUT', at)
        box(s, -.23, .23, -.23, .22, .44, .485, seat, at)
        box(s, -.2, .2, .185, .215, .70, 1.02, seat, at)
        for y in (-.2, .2):
            box(s, -.2, .2, y - .012, y + .012, .16, .20, 'WALNUT', at)

    def jar(s, x, y, z, h, mat='CLAY'):
        s.turned([(0, h * .30), (h * .55, h * .34), (h * .8, h * .18), (h, h * .22)], mat, T((x, y, z)) @ up, 12)

    def books(s, x0, x1, y0, z, lying=False):
        x = x0
        while x < x1:
            t, h, d = rng.uniform(.03, .07), rng.uniform(.26, .38), rng.uniform(.18, .25)
            box(s, x, x + t, y0, y0 + d, z, z + h, 'BOOK')
            x += t + (rng.uniform(.05, .25) if rng.random() < .12 else .003)

    out = {}
    USE = 'Soldiers’ quarters: numbers 14 and 31 on the plan of 1774.'
    s = S()
    for x in (-.99, .99):
        for y in (-.42, .40):
            box(s, x - .035, x + .035, y - .035, y + .035, 0, 1.72, 'OAK')
        for z in (.25, 1.18, 1.62):
            box(s, x - .02, x + .02, -.42, .40, z, z + .07, 'OAK')
    bed(s, .36, 'WOOLBROWN')
    bed(s, 1.28, 'WOOLBLUE')
    for z in (.62, .92, 1.22):                                      # ladder at the foot
        box(s, -1.06, -1.03, -.42, -.12, z, z + .04, 'OAK')
    out['bunk'] = s, 'Room bunk', 'I', USE + ' Bunk with straw mattresses.' + NOFIND
    s = S()
    for x in (-.93, .93):
        for y in (-.38, .38):
            box(s, x - .035, x + .035, y - .035, y + .035, 0, .62 if x < 0 else .85, 'OAK')
    box(s, .92, .95, -.38, .38, .5, .82, 'PLANK')
    bed(s, .30, 'WOOLBROWN')
    out['cot'] = s, 'Room low bed', 'I', USE + ' Low bed under the windows.' + NOFIND
    s = S()
    for x in (-.93, .93):
        for y in (-.38, .38):
            box(s, x - .03, x + .03, y - .03, y + .03, 0, .62 if x < 0 else .95, 'OAK')
    box(s, .92, .95, -.38, .38, .5, .92, 'PLANK')
    bed(s, .34, 'LINEN')
    out['sickbed'] = s, 'Room sick bed', 'I', 'Sick quarters: number 20 on the plan of 1774, with the attendant next door.' + NOFIND
    s = S()
    chest(s)
    out['chest'] = s, 'Room chest', 'I', 'A man’s chest for his clothes and things.' + NOFIND
    s = S()
    table(s, 2.4, .72)
    for y in (-.62, .62):
        box(s, -1.15, 1.15, y - .13, y + .13, .42, .46, 'PLANK')
        for x in (-.9, .9):
            box(s, x - .03, x + .03, y - .11, y + .11, 0, .42, 'OAK')
    candle(s, .15, .05, .75)
    for x, y in ((-.7, -.18), (.7, .15), (-.35, .2)):
        s.turned([(0, .10), (.012, .115), (.02, .10)], 'STEEL', T((x, y, .75)) @ up, 14)
        s.turned([(0, .035), (.11, .04), (.11, .033), (.02, .03)], 'STEEL', T((x + .2, y + .04, .75)) @ up, 12)
    jar(s, .42, -.12, .75, .27)
    out['mess'] = s, 'Room table and benches', 'I', 'Table and benches for meals.' + NOFIND
    s = S()                                                         # rack on the wall, six muskets, along x, wall at +y
    box(s, -.75, .75, -.16, 0, .06, .12, 'OAK')
    box(s, -.75, .75, -.13, 0, .98, 1.05, 'OAK')
    for x in (-.72, .72):
        box(s, x - .04, x + .04, -.06, 0, 0, 1.35, 'OAK')
    for k in range(6):
        musket(s, T((-.55 + .22 * k, -.12, .12)) @ R(radians(3), 4, 'X') @ R(-pi / 2, 4, 'Y'))
    out['rack'] = s, 'Room gun rack', 'I', 'Rack with flintlock muskets.' + NOFIND
    s = S()                                                         # cabinet with medicines, back at +y
    for x in (-.6, .57):
        box(s, x, x + .03, -.34, 0, 0, 1.75, 'WALNUT')
    for z in (.08, .5, .85, 1.2, 1.55, 1.72):
        box(s, -.6, .6, -.34, 0, z, z + .025, 'WALNUT')
    box(s, -.6, .6, -.02, 0, 0, 1.75, 'WALNUT')
    for z in (.525, .875, 1.225):
        for k in range(8):
            jar(s, -.5 + .14 * k, -.16 + rng.uniform(-.04, .04), z, rng.uniform(.16, .25), rng.choice(('CLAY', 'PAPER', 'GLASS')))
    out['medicine'] = s, 'Room medicines', 'I', 'Jars of medicine. 147 kinds of ointments, plasters and drugs are recorded in the castle in 1645. The cabinet and its place are imagined.'
    s = S()                                                         # high desk with sloping top
    table(s, 1.5, .8, .86, 'WALNUT', 'WALNUT')
    slope = T((0, 0, .87)) @ R(radians(12), 4, 'X')
    box(s, -.7, .7, -.36, .36, 0, .03, 'WALNUT', slope)
    for x in (-.31, .02):
        box(s, x, x + .29, -.22, .20, .03, .055, 'PAPER', slope)
    box(s, -.33, .33, -.235, .215, .026, .034, 'BOOK', slope)
    s.turned([(0, .04), (.05, .045), (.05, .02)], 'BRASS', T((.55, .3, .95)) @ up, 12)
    candle(s, -.58, .3, .93)
    s.tube([(.55, .3, .98), (.62, .34, 1.2)], [.002, .012], 'PAPER', n=5)
    for x, y in ((-.16, -.16), (.16, -.16), (-.16, .16), (.16, .16)):
        box(s, x - .018, x + .018, -.85 + y - .018, -.85 + y + .018, 0, .60, 'WALNUT')
    box(s, -.19, .19, -1.04, -.66, .60, .64, 'WALNUT')
    out['desk'] = s, 'Room desk', 'I', 'Desk with an account book. The chief bookkeeper lived and worked here: number 33 on the plan of 1774.' + NOFIND
    s = S()
    for x in (-.8, 0, .77):
        box(s, x, x + .03, -.30, 0, 0, 2.0, 'OAK')
    for z in (.10, .56, 1.02, 1.48, 1.97):
        box(s, -.8, .8, -.30, 0, z, z + .03, 'OAK')
    for z in (.13, .59, 1.05, 1.51):
        books(s, -.76, -.10, -.27, z)
        books(s, .05, .70, -.27, z)
    out['shelf'] = s, 'Room account books', 'I', 'Shelves with account books. The company kept its accounts here; the shelves are imagined.'
    s = S()                                                         # long table with cloth, chairs at both sides
    table(s, 5.0, .95, .76, 'WALNUT', 'WALNUT')
    for k in range(6):
        x = -2.05 + .82 * k
        chair(s, T((x, -.72, 0)) @ R(pi, 4, 'Z'))
        chair(s, T((x, .72, 0)))
        for y in (-.30, .30):
            s.turned([(0, .11), (.012, .125), (.02, .11)], 'STEEL', T((x, y, .76)) @ up, 14)
            s.turned([(0, .034), (.008, .034), (.012, .006), (.08, .007), (.10, .03), (.17, .036), (.17, .03), (.11, .02)], 'GLASS', T((x + .19, y * .75, .76)) @ up, 10)
    for x in (-1.6, 0, 1.6):
        candle(s, x, 0, .76)
    out['long'] = s, 'Room long table', 'W', 'Officers ate at the governor’s table, but the room is not named. Table, chairs and their number are imagined.'
    s = S()                                                         # arms on a wall 3.4 m long, wall at +y
    for z in (.95, 1.75):
        box(s, -1.7, 1.7, -.05, 0, z, z + .07, 'WALNUT')
    for k in range(12):
        musket(s, T((-1.55 + .28 * k, -.09, .72)) @ R(-pi / 2, 4, 'Y'))
    for k in range(6):
        for e in (-1, 1):
            a = T((-1.4 + .56 * k, -.05, 2.42)) @ R(radians(90 - e * 38), 4, 'Y')
            s.tube([(-.62, 0, 0), (.45, 0, 0)], .014, 'WALNUT', a, 6)
            s.slab([(.45, -.02), (.52, -.035), (.72, 0), (.52, .035), (.45, .02)], -.005, .005, 'STEEL', a)
    out['arms'] = s, 'Room arms on the wall', 'E', 'The great hall was hung with pikes, muskets and other arms, seen in 1639 to 1645 and again in 1682. Whether they were still there in the 1770s is not known; their order is imagined.'
    s = S()                                                         # bed with curtains, head at +y, 1.5 by 2.0
    for x in (-.78, .78):
        for y in (-1.02, 1.0):
            s.turned([(0, .05), (.3, .05), (.5, .035), (1.2, .03), (2.12, .032)], 'WALNUT', T((x, y, 0)) @ up, 12)
    box(s, -.78, .78, -1.0, 1.0, .30, .42, 'WALNUT')
    soft(s, -.74, .74, -.97, .97, .42, .60, 'LINEN')
    soft(s, -.62, .62, .55, .92, .59, .74, 'LINEN')
    soft(s, -.77, .77, -1.0, .42, .58, .66, 'DAMASK')
    box(s, -.82, .82, -1.06, 1.04, 2.12, 2.17, 'WALNUT')
    n = 40 // F.LIGHT
    for x0, y0, x1, y1, lo in ((-.8, -1.05, .8, -1.05, 1.86), (-.82, -1.05, -.82, 1.02, 1.86), (.82, -1.05, .82, 1.02, 1.86), (-.8, 1.02, .8, 1.02, .3), (-.82, .55, -.82, 1.0, .12), (.82, .55, .82, 1.0, .12), (-.82, -1.03, -.82, -.75, .12), (.82, -1.03, .82, -.75, .12)):
        dx, dy = x1 - x0, y1 - y0
        L = (dx * dx + dy * dy) ** .5
        m = max(4, int(n * L / 2))
        rows = [[(x0 + dx * k / m - dy / L * .018 * sin(k * 2.2), y0 + dy * k / m + dx / L * .018 * sin(k * 2.2), z) for k in range(m + 1)] for z in (lo, 2.14)]
        s.rings(rows, 'DAMASK', closed=False, ends=False)
    out['canopy'] = s, 'Room bed with curtains', 'W', 'Bed with red silk curtains, after the portrait of Dirck Wilre, governor in 1669. The painting is a century older and may not show a room at Elmina.'
    s = S()
    table(s, 1.3, .8, .76, 'WALNUT', 'WALNUT')
    rows = [[(-.72, -.47, z), (.72, -.47, z), (.72, .47, z), (-.72, .47, z)] for z in (.34, .77)]
    s.rings(rows, 'CARPET')
    s.turned([(0, .08), (.02, .07), (.05, .02), (.16, .02)], 'WALNUT', T((-.4, .12, .77)) @ up, 14)
    s.turned([(.17 + .14 * (1 - cos(pi * k / 10)), max(.001, .14 * sin(pi * k / 10))) for k in range(11)], 'BOOK', T((-.4, .12, .77)) @ up, 18, False)
    box(s, .0, .34, -.2, .24, .77, .775, 'PAPER')
    s.turned([(0, .045), (.05, .05), (.05, .02)], 'BRASS', T((.48, .18, .77)) @ up, 12)
    candle(s, .52, -.2, .77)
    chair(s, T((.1, -.85, 0)) @ R(pi, 4, 'Z'), 'DAMASK')
    out['study'] = s, 'Room table with carpet', 'W', 'Table with a carpet, a globe and an inkstand, after the portrait of Dirck Wilre, governor in 1669. The painting is a century older and may not show a room at Elmina.'
    s = S()
    box(s, -.63, .63, -.51, 0, .80, .92, 'WALNUT')
    for z, h in ((0, .82), (.86, .82)):
        box(s, -.6, .6, -.48, 0, z + .04, z + h, 'WALNUT')
        for x in (-.3, .3):
            box(s, x - .25, x + .25, -.495, -.48, z + .12, z + h - .08, 'WALNUT')
            box(s, x - .16, x + .16, -.507, -.495, z + .22, z + h - .18, 'WALNUT')
    box(s, -.66, .66, -.53, 0, 1.68, 1.78, 'WALNUT')
    out['cabinet'] = s, 'Room cabinet', 'W', 'Cabinet of dark wood, after the portrait of Dirck Wilre, 1669, and lists of Dutch officers’ goods at the Cape of 1737 and 1747. Its place is imagined.'
    s = S()
    for k in range(5):
        y, L = -.3 + .15 * k + rng.uniform(-.02, .02), rng.uniform(.9, 1.35)
        pts = [(L * (t / 8 - .5), y + .16 * L * sin(pi * t / 8), .05 + .10 * (t / 8) ** 2) for t in range(9)]
        s.tube(pts, [.052 * (1 - t / 8) ** .6 + .006 for t in range(9)], 'IVORY', n=10)
    out['ivory'] = s, 'Room ivory', 'W', 'Elephant tusks, bought on the coast and shipped to Europe (records of 1715). This group is imagined.'
    s = S()
    for lv in range(3):
        for k in range(5 - lv):
            for j in range(2):
                c = T((-.62 + .31 * k + .155 * lv, -.2 + .4 * j, .14 + .262 * lv)) @ R(pi / 2, 4, 'Z')
                s.turned([(-.18, .118), (-.09, .142), (.09, .142), (.18, .118)], 'OAK', c, 14)
                for x in (-.15, .15):
                    s.turned([(x - .012, .129), (x + .012, .131)], 'GREY', c, 14, False)
    out['kegs'] = s, 'Room small barrels', 'W', 'Small barrels of about 20 pounds, the size used for powder on this coast in 1715. This stack is imagined.'
    s = S()
    for k in range(9):
        jar(s, -.8 + .2 * k, .12 * (k % 2), 0, .42 + .06 * (k % 3))
    out['jars'] = s, 'Room jars', 'W', 'Jars. Lime juice was sent away in jars or casks (records of 1715). This row is imagined.'
    return out


U = 4.75
PLACES = [  # what, x, y, floor, turn in degrees
    *(('bunk', 22.45 + 2.2 * k, 26.80, U, 0) for k in range(8)), *(('chest', 22.4 + 2.2 * k, 26.08, U, 0) for k in range(8)), ('mess', 24.2, 23.75, U, 0), ('mess', 28.6, 23.75, U, 0), ('mess', 37.0, 23.75, U, 0),
    ('rack', 21.17, 23.6, U, 90), ('rack', 40.33, 23.6, U, -90),
    *(('cot', 35.6 + 2.15 * k, -1.18, U, 0) for k in range(4)), *(('chest', 35.4 + 2.15 * k, -1.95, U, 0) for k in range(4)), ('rack', 38.0, -4.78, U, 180),
    *(('sickbed', 56.92, y, U, 0) for y in (9.75, 11.0, 14.5, 15.8, 17.1, 18.4)), ('medicine', 52.95, 12.0, U, 90),
    ('desk', 12.0, 26.55, U, 0), ('shelf', 14.6, 27.38, U, 0), ('shelf', 9.3, 27.38, U, 0), ('chest', 16.6, 27.1, U, 0),
    ('rack', 3.70, -3.9, .02, 90), ('mess', 4.35, -1.75, .02, 90),
    ('long', -1.85, 4.6, FIRST, 90), ('arms', -4.68, 2.3, FIRST, 90),
    ('canopy', -1.72, -3.80, SECOND, 180), ('study', -4.05, -1.75, SECOND, 180), ('cabinet', -3.6, -4.88, SECOND, 180),
    ('ivory', 13.0, -4.1, .02, 0), ('kegs', 15.2, -4.3, .02, 0), ('jars', 17.4, -4.5, .02, 0), ('kegs', 47.8, -4.3, .02, 0)]
GOODS = [('Stock casks lying', 19.0, -4.05, .02, 90), ('Stock bales', 22.6, -4.35, .02, 0), ('Stock bales', 24.3, -4.35, .02, 0), ('Stock casks', 26.0, -4.4, .02, 0), ('Stock casks lying', 28.2, -4.05, .02, 90), ('Stock casks', 49.4, -4.4, .02, 0), ('Stock iron bars', 23.4, -1.05, .02, 0)]


def add(F):
    F.PAINTS.update(MORE)
    sc, made = bpy.context.scene, {}
    dg = bpy.context.evaluated_depsgraph_get()

    def floor(x, y, z):
        hit, p, _, _, o, _ = sc.ray_cast(dg, Vector((x, y, z + 1.0)) / 7, Vector((0, 0, -1)), distance=1.8 / 7)
        if not hit or abs(p.z * 7 - z) > .5:
            print('ROOM floor?', x, y, z, hit and p.z * 7)
            return z
        return p.z * 7

    what = shapes(F)
    spots = [(k, x, y, floor(x, y, z), a) for k, x, y, z, a in PLACES]
    goods = [(k, x, y, floor(x, y, z), a) for k, x, y, z, a in GOODS]
    for k, x, y, z, a in spots:
        if k not in made:
            s, name, mark, about = what[k]
            made[k] = s.done(name, mark, about, 30)
        F.stand(made[k], x, y, z, radians(a))
    for k, x, y, z, a in goods:
        F.stand(bpy.data.meshes[k], x, y, z, radians(a))
    print('rooms:', len(spots) + len(goods), 'pieces', {k: sum(len(p.vertices) - 2 for p in m.polygons) for k, m in made.items()})
