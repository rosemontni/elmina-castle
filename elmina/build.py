"""Builds model B, the real Elmina Castle in the manner of the sculpture (owner: Claude).
  blender -b --factory-startup --python-exit-code 1 -P elmina/build.py
Sizes come from plan.py in metres; forms.py turns them into model units of 7 m.
"""
import os
import sys
from math import atan2, cos, hypot, pi, sin

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'lib')]
sys.dont_write_bytecode = True
import bpy
from mathutils import Matrix, Vector

import components as c
from components import Parts
from forms import *
from plan import *

SW, SA, PW, PD, AD = 'shutter_window', 'arch_shutter', 'panel_window', 'panel_door', 'arch_door'


def rooms(keys, z0, z1):
    return [box('r', *UPPER_ROOMS.get(k, ROOMS[k]), z0, z1) for k in keys]


def vault(k):
    """Ground-floor room under a barrel vault: upright to 1.9 m, crown at 3.7 m."""
    x0, x1, y0, y1 = ROOMS[k]
    lengthwise = x1 - x0 > y1 - y0
    a, b = (y0, y1) if lengthwise else (x0, x1)
    ring = [(a, .02), (b, .02)] + [((a + b) / 2 + (b - a) / 2 * cos(pi * i / 20), 1.9 + 1.8 * sin(pi * i / 20)) for i in range(21)]
    m = Parts()
    if lengthwise:
        m.solid([ring], lambda y, z, i: ((x0, x1)[i] * K, y * K, z * K), 'WALL')
    else:
        m.solid([ring[::-1]], lambda x, z, i: (x * K, (y0, y1)[i] * K, z * K), 'WALL')
    return m.finish('v', 0)


def relief(name, x, y, z, n, rings, out=.09):
    """Plaster moulding on a wall. rings: outline and holes as (sideways, up) from the point."""
    m = Parts()
    m.solid([[(u, w) for u, w in r] for r in rings], lambda u, w, i: (u * K, -out * i * K + .001, w * K), 'WALL')
    return put(m.finish(name, 0), x, y, z, n)


def hood(x, y, z, n, w):
    """Pointed hood over a window."""
    h, t = w * .28, .2
    return relief('Window hood', x, y, z, n, [[(-w / 2, 0), (-w / 2 + t, 0), (0, h - .02), (w / 2 - t, 0), (w / 2, 0), (0, h + t)]], .16)


def roundel(x, y, z, n, r=.3):
    return relief('Roundel', x, y, z, n, [circle(0, 0, r, 28), circle(0, 0, r - .12, 28)[::-1]], .14)


def blind_arch(x, y, z, n, w=1.1, h=1.5, t=.1):
    """Outline of a walled-up arch."""
    def arch(q, base):
        r = w / 2 - q
        return [(-r, base)] + [(r, base)] + [(r * cos(pi * i / 14), h - w / 2 + r * sin(pi * i / 14)) for i in range(15)]
    return relief('Blind arch', x, y, z, n, [arch(0, 0), arch(t, t)[::-1]], .05)


def range_cuts():
    """Rooms and doors of the ranges on both floors; the upper floor repeats the lower (I)."""
    return ([vault(k) if k in VAULTED else box('r', *ROOMS[k], .02, 3.7) for k in RANGE_ROOMS] + [through(x, y, a, w, h, .02) for x, y, a, w, h in DOORS]
            + rooms(RANGE_ROOMS, 4.75, 8.1) + [through(x, y, a, w, h, 4.75) for x, y, a, w, h in UPPER_DOORS]
            + [box('o', 57.8, 59.0, y - w / 2, y + w / 2, BASTION + z, BASTION + z + h) for y, w, z, h in ((-.8, 1.1, 0, 2.1), (-3.75, 1.0, .9, 1.4), (24.0, 1.0, .9, 1.4), (26.8, 1.0, .9, 1.4))]
            + [box('o', x - w / 2, x + w / 2, -5.9, -4.2, BASTION + z, BASTION + z + h) for x, w, z, h in ((53.45, 1.0, 0, 2.1), (55.2, 1.0, .9, 1.4), (57.2, 1.0, .9, 1.4))]
            + [box('o', 50.8, 51.9, 26.5, 28.8, BASTION, BASTION + 2.1)])


def court_buttress():
    """Sloping buttress against the entrance range in the Great Court: size and place read from photographs, about 1 m."""
    wedge('Court buttress', [(0, 0), (2.1, 0), (.75, 4.5), (0, 4.5)], 11.6, 14.9)


def court_stair(x, y, n, left, right, z=4.75, w=1.5, z0=0, run=22, arch=2.2, name='Court stair'):
    """Masonry stair along a wall up to an upper door, with an arch below the landing."""
    ya, yb = sorted((y, y + n * w))
    o = box(name + ' landing', x - .95, x + .95, ya, yb, z0, z)
    cut(o, [through(x, y, 'y', 1.3, arch, z0 + .02, 2.2)])
    tag(cap(o, z - .1), 'floors')
    trim(x, y + n * w, z0, (0, n), 1.3, arch, .16, .08, .3)
    trim(x, y, z, (0, n), 1.2, 2.2, .16, .08, .3)
    for foot, d in ((left, 1), (right, -1)):
        if foot is not None:
            steps(name, foot, y + n * w / 2, z0, z, (d, 0), w, abs(x - d * .95 - foot), run)


WING_BAYS = [2.3, 6.2, 9.5, 13.0, 15.9, 18.5]            # window bays of the entrance wing on the court side, R


def ranges():
    """Three ranges round the Great Court: stores below, rooms above, the walk on top."""
    x1, y0, y1 = EAST[1], FRONT[2], REAR_R[3]
    ring = [(20.6, y0), (x1, y0), (x1, y1), (REAR_R[0], y1), (REAR_R[0], REAR_R[2]), (EAST[0], REAR_R[2]), (EAST[0], 0), (20.6, 0)]
    o = solid('Ranges', ring, FOOT, WALK)
    tag(cap(cut(o, range_cuts()), WALK - .1), 'walls')

    for k in RANGE_ROOMS:
        pave('Room floor', rect(*ROOMS[k]), 0, 'CELL', .022)

    for side in (0, 1):
        doors = [s for s in COURT_STAIRS if s[1] == side]
        free = lambda x, low=False: all(abs(x - s[0]) > 1.35 and not (low and s[2] - .6 < x < (s[3] or s[0] + 1) + .6) for s in doors)
        y, n = (REAR_R[2], (0, -1)) if side else (0, (0, 1))
        for x in [2.4 + i * 3.45 for i in range(14)] if side else WING_BAYS + [21.8 + i * 2.42 for i in range(12)]:      # R
            if free(x):
                fit(SW, x, y, 5.6, n, 1.0, 1.55)
        for x in (8.5, 13.0, 18.0, 27.0, 38.5, 43.5) if side else (16.4, 24.4, 27.6, 38.0, 43.4, 47.6):
            if free(x, True):
                fit(SW, x, y, 1.5, n, .8, .9)
        for x, _, left, right in doors:
            court_stair(x, y, n[1], left, right)
    for y in (3.2, 5.1, 17.6):                                    # the two nearest the corner R, the other I
        fit(SW, EAST[0], y, 5.6, (-1, 0), 1.0, 1.55)
    fit(SW, EAST[0], 4.9, 1.5, (-1, 0), .9, .9)
    for x in (24.0, 30.0, 36.0):
        fit(PD, x, y0, LEDGE, (0, -1), 1.1, 2.2)
    fit(AD, 42.0, y0, LEDGE, (0, -1), 1.6, 2.7)
    for y in (2.2, 4.8, 6.2, 7.6, 10.0, 14.8, 16.6, 18.4, 20.2):  # sea side: nine windows and a door, R
        fit(SW, x1, y, BASTION + .8, (1, 0), .95, 1.35)
    fit(PD, x1, 12.6, BASTION, (1, 0), 1.1, 2.1)
    for x in (55.2, 57.2):                                        # below the front right tower R
        fit(SW, x, y0, BASTION + .9, (0, -1), 1.0, 1.4)
    fit(PD, 53.45, y0, BASTION, (0, -1), 1.0, 2.1)
    fit(AD, 51.35, y1, BASTION, (0, 1), 1.1, 2.1)                  # beside the rear right tower R

    for a in ((57.4, 57.91, -1.4, -.2), (52.95, 54.0, -4.38, -3.9), (50.8, 51.9, 26.2, 26.67), (57.4, 57.91, 12.0, 13.2)):      # a step inside each outer door I
        tag(cap(box('Door step', *a, 4.74, 5.03)), 'floors')

    pave('Walk paving', rect(20.9, 54.2, y0 + .5, -.5), WALK, 'SCREED')
    pave('Walk paving', rect(EAST[0] + .5, x1 - .5, -1.6, 22.4), WALK, 'SCREED')
    pave('Walk paving', rect(.2, 53.3, REAR_R[2] + .5, y1 - .5), WALK, 'SCREED')
    parapet('Walk wall outer', [(20.6, y0), (50.8, y0)], WALK)
    parapet('Walk wall outer', [(x1, 1.2), (x1, 21.9)], WALK)
    parapet('Walk wall outer', [(52.6, y1), (.2, y1)], WALK)
    parapet('Walk wall inner', [(.2, REAR_R[2]), (49.6, REAR_R[2]), (EAST[0], 19.6), (EAST[0], 2.5), (49.8, 0), (20.6, 0)], WALK)
    for q in ([(49.6, 22.1), (52.2, 22.1), (52.2, 19.6)], [(49.8, 0), (52.2, 2.5), (52.2, 0)]):
        tag(cap(solid('Corner bracket', ccw(q), 6.2, WALK)), 'walk')


def hall():
    """The great house round the Inner Court. Ground floor M; the floors above repeat its walls (I)."""
    x0, x1, y0, y1 = ROOMS['55']
    fx, fy = HALL_FRONT
    sx, sy, sr = SPIRAL

    def cuts():
        return ([box('c', x0, x1, y0, y1, .02, 30), solid('s', circle(sx, sy, sr, 40), .02, SECOND + 2.4)]
                + [vault(k) if k in VAULTED else box('r', *ROOMS[k], .02, 3.8) for k in HALL_ROOMS] + [box('r', *r, FIRST, SECOND - .5) for r in UP.values()]
                + [through(x, y, a, w, h, z) for z, ds in ((.02, HALL_DOORS), (FIRST, HALL_FIRST), (SECOND, HALL_SECOND)) for x, y, a, w, h in ds]
                + [solid('t', circle(ROUND[0], ROUND[1], ROUND[2] - .7), SECOND, SECOND + 2.8), through(-25.0, 17.4, 'x', 1.1, 2.1, SECOND),
                   box('o', .8, 2.0, -6.6, -3.6, 4.75, 6.95)]
                + [through(*HALL_ARCADE, .02), through(fx, fy, 'x', 1.6, 2.0, STAGE), through(fx, fy, 'x', 1.5, 2.6, FIRST)])
    for z0, z1 in ((0, FIRST), (FIRST, SECOND)):
        spiral('Winding stair', sx, sy, sr - .05, z0, z1, 24, 0, 1.0)

    ga, gb = COURT_GALLERY
    for z in (FIRST, SECOND):
        tag(cap(box('Court gallery', ga, gb - .02, y0, y1, z - .4, z)), 'floors')
    g = box('Court gallery arcade', gb - .55, gb, y0, y1, 0, 12.2)               # three storeys of three arches, plan U, heights R
    bays = [(y0 + (y1 - y0) * (i + .5) / 3, (y1 - y0) / 3 - .75) for i in range(3)]
    cut(g, [hole(gb, y, z, (1, 0), w, h, 1) for y, w in bays for z, h in ((.02, 4.1), (FIRST + .95, 2.3), (SECOND + .02, 2.6))])
    tag(g, 'walls')
    tag(cap(box('Court gallery roof', ga, gb - .56, y0, y1, 11.9, 12.2)), 'floors')
    for y, w in bays:
        parapet('Court gallery rail', [(gb - .1, y - w / 2), (gb - .1, y + w / 2)], SECOND, .95, .2, True, .6)
    b = box('Court balcony', gb, x1, y0, y0 + 1.25, 0, SECOND)                   # balcony on tall arches, plan U, heights R
    cut(b, [box('i', gb - 1, x1 - .02, y0 - 1, y0 + .75, -1, SECOND - .5)]
        + [hole(x, y0 + 1.25, .02, (0, 1), w, h, 1) for x, w, h in ((-13.0, 3.5, 7.6), (-9.95, 1.3, 7.0), (-16.05, 1.5, 7.0))])
    tag(cap(b, SECOND - .1), 'walls')
    parapet('Court balcony rail', [(x1, y0 + 1.25), (gb, y0 + 1.25)], SECOND, 1.0, .2, True, .6)

    z = SECOND
    wings = (('Hall', (x1, 0, y0, 20.4), HALL_EAVE, ('front south', 'front middle', 'cabinet', 'front north', 'closet', 'back room', 'back north')),
             ('West wing', (-25.4, 0, FRONT[2], y0), WEST_EAVE, ('long room', 'corner room')),
             ('North wing', (-25.4, x1, y1, 20.4), NORTH_EAVE, ('north cross', 'north inner', 'north outer')),
             ('Store wing', (-25.4, x0, y0, y1), 12.2, ('west south', 'west north')))
    for name, r, ze, keys in wings:
        o = box(name, *r, FOOT, ze)
        q = [UP[k] for k in keys]
        cut(o, cuts() + [box('r', max(a, r[0] + .6), min(b, r[1] - .6), max(d, r[2] + .6), min(e, r[3] - .6), z, ze - .4) for a, b, d, e in q])
        tag(o, 'walls')
    pave('Roof terrace paving', rect(-24.9, gb - .4, y0 + .1, y1 - .1), 12.2, 'SCREED')
    parapet('Roof terrace wall', [(gb, y0), (gb, y1)], 12.2, 1.0, .3)
    o = box('Entrance wing', 0, 20.6, FRONT[2], 0, FOOT, WING_EAVE)
    cut(o, range_cuts() + [b for zz in (WALK + .3, 12.6) for b in (box('r', .8, 9.8, -4.9, -.7, zz, zz + 2.9), box('r', 10.5, 19.9, -4.9, -.7, zz, zz + 2.9),
                                                   through(10.15, -2.9, 'x', 1.1, 2.1, zz), through(1.4, -5.6, 'y', 1.0, 2.1, zz))]
        + [through(20.2, -3.7, 'x', 1.2, 2.3, WALK + .02), solid('s', circle(18.5, -2.1, 1.2, 40), WALK + .3, 13.5),
           box('o', .8, 2.0, -6.6, -3.6, 4.75, 6.95), box('o', .8, 4.2, -4.7, -3.6, 4.75, 6.95)])
    spiral('Winding stair', 18.5, -2.1, 1.15, WALK + .3, 12.6, 18, 2.4, 1.0)
    tag(o, 'walls')
    pave('Inner court paving', rect(x0, x1, y0, y1), 0, 'FLAGS')
    hipped('Hall roof', -8.6, 0, -3.4, 20.4, HALL_EAVE, HALL_RIDGE, (0, 1), along='y')
    hipped('Entrance wing roof', -1.2, 20.6, FRONT[2], 0, WING_EAVE, WING_RIDGE)
    hipped('West wing roof', -25.4, -2.6, FRONT[2], .4, WEST_EAVE, WEST_RIDGE, (1, 0))
    hipped('North wing roof', -25.4, -8.2, 12.2, 20.4, NORTH_EAVE, NORTH_RIDGE, (0, 0))
    for x in (-25.4, -8.8):
        wedge('North wing gable', [(12.2, NORTH_EAVE), (20.4, NORTH_EAVE), (16.3, NORTH_RIDGE - .25)], x, x + .3)

    for y in (3.4, 6.4, 14.4, 17.4):                              # court front R
        fit(SW, 0, y, SECOND + .5, (1, 0), 1.35, 1.6)
        hood(0, y, SECOND + 2.35, (1, 0), 1.9)
        fit(SW, 0, y, FIRST + 1.1, (1, 0), 1.45, 1.05)
    for y in (4.9, 15.9):
        roundel(0, y, SECOND + 2.65, (1, 0))
    fit(SW, 0, 10.4, SECOND + .3, (1, 0), 1.35, 2.2)
    for zz in (WALK + .9, 12.9):
        for x in (6.6, 9.8, 13.0, 16.2, 19.0):
            fit(SW, x, FRONT[2], zz, (0, -1), 1.15, 1.75)
        for x in WING_BAYS[:5] if zz > 12 else WING_BAYS:
            fit(SW, x, 0, zz, (0, 1), 1.15, 1.75)
    for y in (-4.6, -1.5):
        fit(SW, 20.6, y, 12.9, (1, 0), 1.15, 1.75)
    fit(PD, 20.6, -3.7, WALK, (1, 0), 1.2, 2.3)
    for x in (12.0, 15.0, 18.0):
        fit(PW, x, FRONT[2], LEDGE + 1.6, (0, -1), 1.0, 1.2)
    for y, w, h, z in ((3.9, 1.1, 1.6, FIRST + 1.1), (6.2, 1.1, 1.6, FIRST + 1.1), (3.9, 1.1, 1.8, SECOND + .6), (6.2, 1.1, 1.8, SECOND + .6), (10.0, 1.7, 2.5, SECOND + .1)):
        fit(SW, x1, y, z, (-1, 0), w, h)                          # hall side of the small court, R
    for i in range(5):
        blind_arch(x1, 2.6 + i * 2.0, 3.75, (-1, 0))
    for x in (-15.1, -11.6):                                      # far side: paired arched windows under hoods, R
        for d in (-.5, .5):
            fit(SA, x + d, y1, SECOND + .5, (0, -1), .85, 1.8)
        hood(x, y1, SECOND + 2.5, (0, -1), 2.3)
    for x in (-16.7, -13.35):
        roundel(x, y1, SECOND + 2.8, (0, -1), .33)
    for x in (-16.0, -13.7, -11.2):
        fit(SA, x, y1, FIRST + 1.1, (0, -1), .8, 1.1)
    for x, z in ((-14.6, SECOND + .5), (-11.6, SECOND + .5), (-11.2, FIRST + 1.1)):
        fit(SW, x, y0, z, (0, 1), 1.1, 1.5)
    for x in (-21.0, -13.2):                                      # terrace side: a door up a double stair and two windows, R
        fit(SW, x, 20.4, 7.2, (0, 1), 1.1, 1.45)
    fit(AD, -17.0, 20.4, 6.6, (0, 1), 1.2, 2.1)
    tag(cap(box('Terrace door landing', -17.75, -16.25, 18.1, 19.25, FIRST - .02, 6.6)), 'floors')                             # the room floor lies 1.9 m lower I
    steps('Terrace door steps', -13.2, 18.68, FIRST, 6.6, (-1, 0), 1.15, 3.05, 10)
    court_stair(-17.0, 20.42, 1, -20.6, -13.4, 6.6, 1.4, REAR, 11, 1.5, 'Terrace stair')
    tag(cap(solid('Well', circle(-14.0, 4.2, .9, 40), 0, .9, holes=[circle(-14.0, 4.2, .6, 40)])), 'floors')

    a = box('West arcade', -25.4, -4.0, CURTAIN_Y, FRONT[2], SECOND - .2, WEST_EAVE)      # seven arches R, floor and place M U
    cut(a, [box('i', -24.9, -4.2, CURTAIN_Y + .45, FRONT[2] + .4, SECOND + .02, WEST_EAVE - .4)]
        + [hole(-23.8 + i * 3.0, CURTAIN_Y, SECOND + .02, (0, -1), 2.3, 3.6, 1) for i in range(7)] + [hole(-25.4, -6.45, SECOND + .02, (-1, 0), 1.2, 3.0, 1)])
    tag(a, 'walls')
    parapet('Arcade rail', [(-25.2, CURTAIN_Y), (-17.6, CURTAIN_Y)], SECOND, .95, .15, True, .8)
    parapet('Arcade rail', [(-25.2, -5.85), (-25.2, -7.05)], SECOND, .95, .15, True, .6)
    for i in (0, 1, 2, 4, 5, 6):
        fit(AD, -23.8 + i * 3.0, FRONT[2], SECOND + .05, (0, -1), 1.3, 2.5)
    roof('Arcade roof', [[(-25.9, -8.05, WEST_EAVE - .15), (-3.9, -8.05, WEST_EAVE - .15), (-3.9, -5.9, WEST_EAVE + .72), (-25.9, -5.9, WEST_EAVE + .72)]], [])


def court():
    """Great Court: stage, double stair with porch, fan steps, free-standing block."""
    w = REAR_R[2]
    pave('Great Court paving', rect(0, EAST[0], 0, w), 0, 'FLAGS')
    for r in ((0, 7.2, 5.9, 16.2), (0, 3.5, 0, 5.9), (0, 3.5, 16.2, w)):
        tag(box('Stage', *r, -.3, STAGE), 'floors')
        pave('Stage paving', rect(.05, r[1] - .1, r[2] + .05, r[3] - .05), STAGE, 'FLAGS')
    for y in (2.95, w - 2.95):
        steps('Stage flight', 7.1, y, 0, STAGE, (-1, 0), 5.8, 3.6, 10)
    pod = box('Stair landing', 0, 2.9, 8.7, 12.1, STAGE, FIRST)
    cut(pod, [hole(2.9, 10.4, STAGE + .02, (1, 0), 1.4, 2.0, 3.4)])
    tag(cap(pod, FIRST - .1), 'floors')
    steps('Porch stair', 1.45, 4.6, STAGE, FIRST, (0, 1), 2.8, 4.1, 16)
    steps('Porch stair', 1.45, 16.2, STAGE, FIRST, (0, -1), 2.8, 4.1, 16)
    porch = box('Porch', 0, 2.9, 8.8, 12.0, FIRST, 8.8)
    cut(porch, [box('i', -.3, 2.4, 9.3, 11.5, FIRST + .01, 8.2), hole(2.9, 10.4, FIRST + .01, (1, 0), 1.9, 3.3, 1),
                hole(1.4, 8.8, FIRST + .01, (0, -1), 1.5, 2.9, 1), hole(1.4, 12.0, FIRST + .01, (0, 1), 1.5, 2.9, 1)])
    tag(porch, 'walls')
    tag(cap(box('Porch cornice', 0, 3.15, 8.55, 12.25, 8.8, 9.1)), 'walls')
    parapet('Porch balcony', [(0, 8.7), (3.0, 8.7), (3.0, 12.1), (0, 12.1)], 9.1, 1.0, .25, True, .8)
    trim(0, 10.4, FIRST, (1, 0), 1.5, 2.6)
    for y, a in ((.05, pi / 2), (w - .05, 0)):                    # fan steps in both corners, M T
        o = tag(c.beehive_steps(3.3 * K, 2.4 * K, treads=9), 'floors')
        o.matrix_world = Matrix.Translation((.05 * K, y * K, STAGE * K + .012)) @ Matrix.Rotation(a, 4, 'Z')
        o.name = 'Fan steps'
    trim(9.4, 0, 0, (0, 1), 2.0, 2.9)
    for x, y, a, dw, dh in DOORS:
        if abs(y + .35) < .01 and x != 9.4:
            trim(x, 0, 0, (0, 1), dw, dh, .16, .08, .3)
        if y == 22.4:
            trim(x, w, 0, (0, -1), dw, dh, .16, .08, .3)
        if x == 52.5:
            trim(EAST[0], y, 0, (-1, 0), dw, dh, .16, .08, .3)
    put(c.lettering('skull'), 31.8, 1.56, 2.85, (0, 1), .62, 'Lettering skull')

    x0, x1, y0, y1, zt, zr = KEEP
    k = box('Court block', x0, x1, y0, y1, -.3, zt)
    cut(k, [box('i', x0 + .7, x1 - .6, y0 + .7, y1 - .7, z, z + 3.2) for z in (.02, 4.2)]
        + [hole(x0, 10.0, .02, (-1, 0), 1.4, 2.4, 1), hole(x0 + 10, y1, 4.2, (0, 1), 1.2, 2.2, 1)])
    tag(k, 'walls')
    trim(x0, 10.0, 0, (-1, 0), 1.4, 2.4, .18)
    for y in (y0 + .35, 8.6, 11.4, y1 - .35):
        tag(box('Court block pilaster', x0 - .16, x0 + .1, y - .3, y + .3, 0, zt - .2, 'ROOF'), 'walls')
    for z in (1.6, 5.2):
        for y in (7.6, 12.4):
            fit(SW, x0, y, z, (-1, 0), .9, 1.4)
        for i in range(5):                                        # stair side I
            if not (z > 4 and i == 2 or z < 4 and i in (1, 2)):      # the stair and its landing cover two of the lower windows
                fit(SA if z > 4 else SW, x0 + 2.8 + i * 3.6, y1, z, (0, 1), 1.05, 1.4)
    fit(SW, x0, 10.0, 5.2, (-1, 0), 1.3, 1.4)
    for x, w in ((34.1, 1), (36.3, 1), (38.2, 1), (39.5, .55), (40.8, 1), (42.8, 1), (45.0, 1), (47.3, 1), (49.6, 1)):      # entrance side R
        fit(SA, x, y0, 4.9, (0, -1), w, 1.15 if w < 1 else 1.65)
    for x in (40.9, 45.6, 50.4):
        fit(SW, x, y0, 1.4, (0, -1), 1.2, 1.2)
    parapet('Court block parapet', [(x1, y1), (x0, y1), (x0, y0), (x1, y0)], zt, .9, .35, False)
    tag(cap(box('Court block gable step', x0, x0 + .35, 8.3, 11.7, zt + .88, zt + 1.35)), 'walls')
    hipped('Court block roof', x0 + .5, x1, y0 + .5, y1 - .5, zt - .05, zr, (0, 0), 0)
    wedge('Court block gable', [(y0 + .5, zt), (y1 - .5, zt), ((y0 + y1) / 2, zr - .2)], x0 + .55, x0 + .8)
    steps('Court block stair', x0 + 3.4, y1 + .75, 0, 4.2, (1, 0), 1.4, 5.8, 18)
    tag(cap(box('Court block landing', x0 + 9.2, x0 + 10.8, y1, y1 + 1.45, 0, 4.2)), 'floors')


def towers():
    for name, (x0, x1, y0, y1, zt) in TOWERS.items():
        right = 'right' in name
        if not right:                                             # stands a hand proud of the range below
            x0, x1, y0, y1 = x0 - .12, x1 + .12, y0 - .12, y1 + .12
        o = box('Tower ' + name, x0, x1, y0, y1, BASTION - .4 if right else WALK - .1, zt)
        ks = [box('i', x0 + .7, x1 - .7, y0 + .7, y1 - .7, WALK + .02, WALK + 3.3), box('i', x0 + .5, x1 - .5, y0 + .5, y1 - .5, zt - .9, zt + 1)]
        dx, dy = (x0 + 2, y0 + .35) if name == 'rear right' else (x0 + 2, y1 - .35) if right else (x1 - .35, (y0 + y1) / 2)
        cut(o, ks + [through(dx, dy, 'y' if right else 'x', 1.2, 2.3, WALK + .02, .8)])
        if right:
            cut(o, [box('i', 0, EAST[1] - .02, -20, 40, 0, WALK - .1)])
        tag(cap(o, zt - 1), 'walls')
        ring = rect(x0, x1, y0, y1)
        merlons('Tower crown ' + name, ring + ring[:1], zt, 1.0, .5, 1.1, .75, .3)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        front = name == 'front right'
        for s in (-1.4, 1.4):
            if right:
                fit(SW, x1, cy + s, WALK + 1, (1, 0), 1.1, 1.6)
                if front and s > 0:
                    fit(PD, x1, -.8, BASTION, (1, 0), 1.1, 2.1)
                else:
                    fit(SW, x1, cy + s, BASTION + .9, (1, 0), 1.0, 1.4)
            if name == 'rear left':
                fit(SW, cx + s, y1, WALK + .5, (0, 1), .8, .9)
            elif not front:
                fit(SW, cx + s, y1, WALK + 1, (0, 1), 1.1, 1.6)
        if front:                                                 # door and window to the entrance walk R
            fit(PD, x0, -4.2, WALK, (-1, 0), 1.1, 2.2)
            fit(SW, x0, -1.6, WALK + 1, (-1, 0), 1.0, 1.5)
        if right:
            fit(PD, x0 + 2, y1 if front else y0, WALK, (0, 1 if front else -1), 1.2, 2.3)
        else:
            fit(PD, x1, cy, WALK, (1, 0), 1.2, 2.3)
            fit(SW, x0, cy, WALK + 1, (-1, 0), 1.1, 1.6)

    o = solid('Octagonal tower', offset(OCTAGON, -.9), FOOT, OCT_TOP, top=OCTAGON)
    ins = [(x, min(y, -6.0)) for x, y in offset(OCTAGON, .8)]
    cut(o, [solid('i', ins, z, z + h) for z, h in ((4.75, 3.4), (WALK + .3, 2.9), (12.6, 3.2), (OCT_TOP - 1.0, 2))]
        + [through(1.4, -5.6, 'y', 1.0, 2.1, z) for z in (WALK + .3, 12.6)] + [box('o', .8, 2.0, -6.6, -3.6, 4.75, 6.95)])
    tag(cap(o, OCT_TOP - 1.1), 'walls')
    for a, b in zip(OCTAGON[1:4], OCTAGON[2:5]):
        a, b = Vector(a), Vector(b)
        d, m = (b - a).normalized(), (a + b) / 2
        for z in (WALK + 1.2, 13.4):
            p = m + Vector((d.y, -d.x)) * .9 * (OCT_TOP - z) / (OCT_TOP - FOOT)
            fit(PW, p.x, p.y, z, (d.y, -d.x), 1.15, 1.6)

    x, y, r, rb, zb = ROUND
    b = solid('Round tower base', circle(x, y, rb + .5), FOOT, zb, top=circle(x, y, rb))
    q = solid('Round tower', circle(x, y, r), zb - .1, ROUND_TOP)
    ks = [solid('i', circle(x, y, r - .7), z, z + 3) for z in (SECOND, 12.6)] + [solid('i', circle(x, y, r - .45), ROUND_TOP - .8, ROUND_TOP + 1)]
    for a, z, w, h in ((95, 14.3, .8, 1.1), (150, 14.3, .8, 1.1), (205, 14.3, .8, 1.1), (100, 12.65, .9, 1.1), (160, 12.65, .9, 1.1), (140, 9.6, .95, 1.4), (205, 9.6, .95, 1.4)):      # three rings R
        e = (cos(a * pi / 180), sin(a * pi / 180))
        ks.append(hole(x + e[0] * r, y + e[1] * r, z, e, w, h, .9, z != 12.65))
    ks += [through(-25.0, 17.4, 'x', 1.1, 2.1, SECOND), solid('s', circle(x - .5, y + .75, .95, 32), SECOND, 13.5)]
    cut(q, ks)
    spiral('Winding stair', x - .5, y + .75, .9, SECOND, 12.6, 16, 0, 1.0)
    for o in (b, q):
        tag(cap(o, zb - .2), 'walls')


def outworks():
    back, side = REAR_R[3], FRONT[2]
    foot = SEA_WALL + [(48.6, 31.9)]                              # sea front with its three points
    m = solid('Sea bastions', offset(foot, -1.5), FOOT, BASTION, top=foot)
    cut(m, [box('i', 40, EAST[1] - .02, side + .02, back - .02, -9, 20)])
    tag(m, 'walls')
    pave('Sea terrace paving', [(EAST[1] + .1, side - .1), (49.8, side - .1), (49.8, -11.7), (69.9, -13.4), (67.9, 1.2), (68.0, 22.6), (70.0, 37.0),
                                (51.3, 35.4), (51.3, back + .1), (EAST[1] + .1, back + .1)], BASTION, 'FLAGS')
    merlons('Sea battlement', [(48.6, -8.4)] + SEA_WALL, BASTION, 1.6, 1.0)

    y1, lean = 31.8, 1.4                                          # rear wall with the Gate of No Return
    wall_y = lambda z: y1 + lean * (REAR - z) / (REAR - FOOT)
    well = lambda d: solid('i', circle(ROUND[0], ROUND[1], ROUND[3] + d), -9, 9)
    w = solid('Rear wall', rect(-26.6, 50.4, 26, y1 + lean), FOOT, REAR, top=rect(-26.6, 50.4, 26, y1))
    cut(w, [box('i', REAR_R[0] - .2, 60, 20, back - .02, -9, 9), through(NO_RETURN_X, 30.4, 'y', 1.5, 2.9, .02, 4)])
    tag(w, 'walls')
    pave('Rear ledge paving', rect(-11, 50.2, back + .1, y1 - .9), REAR, 'SETTS')
    t_ = box('Rear terrace', -26.0, REAR_R[0] - .1, 20.42, back, FOOT, REAR)
    cut(t_, [well(.4)])
    tag(t_, 'walls')
    tag(cap(box('Rear passage', REAR_R[0] - .1, -.02, 20.42, REAR_R[2] - .02, FOOT, REAR)), 'walls')
    pave('Rear terrace paving', rect(-21.2, -11.4, 20.6, y1 - .9), REAR, 'SETTS')
    pave('Rear terrace paving', rect(-25.6, -21.2, 23.0, y1 - .9), REAR, 'SETTS')
    pave('Walk paving', rect(-10.8, -6.5, REAR_R[2] + .4, back - .4), WALK, 'SCREED')
    parapet('Walk wall outer', [(-6.4, back), (REAR_R[0], back), (REAR_R[0], REAR_R[2])], WALK)
    merlons('Rear battlement', [(50.2, y1), (-26.6, y1)], REAR, 1.4, .9)
    for x in (12.0, 24.5):                                        # sloping buttresses, R
        wedge('Buttress', [(31.6, FOOT), (37.6, FOOT), (32.4, 3.6), (31.6, 3.6)], x, x + 1.3)
    trim(NO_RETURN_X, wall_y(.4), .02, (0, 1), 1.5, 2.9, .24, .1, .9)
    put(c.lettering('gate'), NO_RETURN_X, wall_y(3.6) + .04, 3.85, (0, 1), .75, 'Lettering gate')
    steps('Rear stair', -9.0, 21.2, REAR, FIRST + 2.4, (1, 0), 1.3, 4.0, 9)

    top = LEDGE + .9                                              # entrance side
    cu = curtain('Entrance curtain', [(4.4, CURTAIN_Y), (49.0, CURTAIN_Y)], FOOT, top, .5, .9)
    le = box('Entrance ledge', 4.4, 49.2, CURTAIN_Y + .4, side - .01, FOOT, LEDGE)
    gx, gy = INNER_GATE
    cut(cu, [through(gx, gy, 'y', 2.0, 2.9, .02, 2.2)])
    cut(le, [through(gx, -6.6, 'y', 2.0, 2.9, .02, 1.6)])
    tag(le, 'walls')
    pave('Entrance ledge paving', rect(9.6, 48.8, CURTAIN_Y + .6, side - .1), LEDGE, 'SETTS')
    merlons('Entrance battlement', [(9.4, CURTAIN_Y), (48.8, CURTAIN_Y)], top, 1.1, .45, 1.5, .9, .35)
    pave('Gate passage paving', rect(gx - 1, gx + 1, CURTAIN_Y - .2, side + .8), .0, 'FLAGS')
    panel = box('Gate panel', 5.0, 9.4, CURTAIN_Y - 1.0, CURTAIN_Y + .8, FOOT, 8.2)
    cut(panel, [through(gx, gy, 'y', 2.0, 2.9, .02, 2.2), box('i', 5.4, 6.2, CURTAIN_Y - 2, CURTAIN_Y + 2, 6.4, 7.2), hole(7.9, CURTAIN_Y - 1, 5.9, (0, -1), 1.0, 1.5, 2)])
    tag(cap(panel, 8), 'walls')
    trim(gx, CURTAIN_Y - 1, 0, (0, -1), 2.0, 2.9)
    for kind, z in (('title', 3.7), ('dates', 2.5)):
        put(c.lettering(kind), 21.5, CURTAIN_Y - .9 * (top - z + .5) / (top - FOOT) - .04, z, (0, -1), 1, 'Lettering ' + kind)
    timber()

    o = solid('West bastion', offset(ccw(WEST_BASTION), -1.9), FOOT, WEST, top=ccw(WEST_BASTION))
    cut(o, [box('i', -25.42, 9, CURTAIN_Y - .02, 30, -9, 20), box('i', -17.4, 9, -9.72, 30, -9, 20)])
    tag(o, 'walls')
    pave('West bastion paving', offset(ccw(WEST_BASTION), .9), WEST, 'FLAGS')
    merlons('West battlement', WEST_PATH + [(-17.0, -9.9)], WEST, 1.0, .9, 3.0, 1.0, .35)
    sa, sb = LEDGE_STEPS
    tag(box('Arcade base', -25.4, -4.0, CURTAIN_Y, side - .02, FOOT, SECOND - .01), 'walls')
    tag(box('West ledge', sa, sb, -9.7, CURTAIN_Y - .02, FOOT, WEST), 'walls')
    tag(box('West ledge', sb, -4.0, -9.7, CURTAIN_Y - .02, FOOT, SECOND), 'walls')
    steps('Ledge steps', sa, (CURTAIN_Y - 9.4) / 2, WEST, SECOND, (1, 0), 1.7, sb - sa, 10)
    pave('West ledge paving', rect(sb + .1, -5.4, -9.1, CURTAIN_Y - .1), SECOND, 'SETTS')
    parapet('West ledge wall', [(sb, -9.7), (-5.2, -9.7)], SECOND, 1.0)


def timber():
    """Open timber stair from the front right bastion to the walk, R."""
    m = Parts()
    ya, yb, z0, z1, n = -9.9, -5.8, BASTION, WALK, 14

    def bar(profile, x, w, color):
        m.solid([profile], lambda y, z, k: ((x + w * k) * K, y * K, z * K), color)
    for i in range(n):
        y, z = ya + (yb - ya) * i / n, z0 + (z1 - z0) * (i + 1) / n
        bar([(y, z - .08), (y + .36, z - .08), (y + .36, z), (y, z)], 51.0, 1.4, 'CAP')
    for x in (50.9, 52.4):
        bar([(ya, z0), (ya + .35, z0), (yb, z1 - .3), (yb, z1 + .02), (ya, z0 + .3)], x, .1, 'CAP')
        bar([(ya, z0 + .95), (yb, z1 + .95), (yb, z1 + 1.05), (ya, z0 + 1.05)], x, .1, 'WALL')
        for i in range(6):
            y, z = ya + .05 + (yb - ya - .1) * i / 5, z0 + (z1 - z0) * i / 5
            bar([(y - .07, z), (y + .07, z), (y + .07, z + 1.1), (y, z + 1.25), (y - .07, z + 1.1)], x, .1, 'WALL')
    tag(m.finish('Timber stair', 0), 'floors')


def yard_things():
    """Dovecote on its pillar, cistern stair, well and stone compass of the Service Yard (1774)."""
    x, y = DOVECOTE
    tag(cap(box('Dovecote pillar', x - .9, x + .9, y - .9, y + .9, YARD - .1, YARD + 2.6)), 'walls')
    tag(box('Dovecote', x - 1.15, x + 1.15, y - 1.15, y + 1.15, YARD + 2.62, YARD + 4.2, 'NAVY'), 'walls')
    for n in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for k in (-.6, 0, .6):
            p = (x + n[0] * 1.16 + n[1] * k, y + n[1] * 1.16 + n[0] * k)
            tag(box('Dovecote hole', p[0] - (.02 if n[0] else .13), p[0] + (.02 if n[0] else .13), p[1] - (.02 if n[1] else .13), p[1] + (.02 if n[1] else .13), YARD + 3.2, YARD + 3.5, 'DARK'), 'walls')
    o = 1.45
    c4 = [(x - o, y - o), (x + o, y - o), (x + o, y + o), (x - o, y + o)]
    roof('Dovecote roof', [[(*a, YARD + 4.2), (*b, YARD + 4.2), (x, y, YARD + 5.6)] for a, b in zip(c4, c4[1:] + c4[:1])], [])
    x, y = CISTERN_STAIR
    parapet('Cistern stair wall', [(x + 1.9, y - .95), (x + 1.9, y + .95), (x - 1.9, y + .95)], YARD, .9, .2, False)
    parapet('Cistern stair wall', [(x - 1.9, y - .95), (x + 1.9, y - .95)], YARD, .9, .2, False)
    x, y = YARD_WELL
    o = box('Yard well', x - .7, x + .7, y - .6, y + .6, YARD - .1, YARD + .8)
    cut(o, [box('i', x - .45, x + .45, y - .35, y + .35, YARD - .05, YARD + 2)])
    tag(cap(o, YARD + .7), 'walls')
    x, y, r = COMPASS
    k = r + .1
    for a, b, d, e in ((-k - .2, k + .2, -k - .2, -k), (-k - .2, k + .2, k, k + .2), (-k - .2, -k, -k, k), (k, k + .2, -k, k)):
        tag(box('Compass kerb', x + a, x + b, y + d, y + e, YARD - .1, YARD + .22), 'walls')
    m = Parts()                                                   # small dark pebbles, with the rays and the ring in lines of black ones, after the photograph
    flat = lambda z: lambda u, w, i: (u * K, w * K, (YARD + z * i) * K)
    m.solid([[(x - k, y - k), (x + k, y - k), (x + k, y + k), (x - k, y + k)]], flat(.10), 'PEBBLES')
    line = lambda pts: m.solid([pts], flat(.106), 'BASE')
    for i in range(16):                                           # rays: pairs of lines that meet at the ring
        t, L, w = 2 * pi * i / 16, r * (.98 if i % 2 == 0 else .80), .05
        for side in (-1, 1):
            p, q, u = Vector((cos(t + side * .10), sin(t + side * .10))) * .22 * r, Vector((cos(t), sin(t))) * L, Vector((-sin(t), cos(t))) * w / 2
            line([(x + v.x, y + v.y) for v in (p - u, q - u, q + u, p + u)])
    ring = [(cos(2 * pi * i / 64), sin(2 * pi * i / 64)) for i in range(64)]
    m.solid([[(x + a * r * .80, y + b * r * .80) for a, b in ring], [(x + a * (r * .80 - .06), y + b * (r * .80 - .06)) for a, b in ring[::-1]]], flat(.106), 'BASE')
    for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):       # five white marks
        m.solid([[(x + a * r * .92 + .16 * p, y + b * r * .92 + .16 * q) for p, q in ring[::4]]], flat(.112), 'WALL')
    tag(m.finish('Compass', 0), 'floors')


def drawbridge(a, u, s, w, z, reach):
    """Timber leaf hinged at posts in the ditch, lifted from the outer side by chains from two balanced beams.
    Leaf, beams and chains share one frame: local X is the hinge, local -Y reaches outwards. All turn by 'lift' degrees about -X."""
    hinge, arm = a + u * reach, reach * .92
    leaf, beam, chain = Parts(), Parts(), Parts()
    leaf.box(0, -(reach - .03) * K, -.16 * K, (w - .1) * K, (reach - .06) * K, .16 * K, 'CAP')
    for i in range(int(reach / .3)):
        leaf.box(0, -(.29 + i * .3) * K, 0, (w - .16) * K, .26 * K, .03 * K, 'NAVY')
    for k in (-1, 1):
        x = k * (w / 2 - .25)
        beam.box(x * K, -(arm + .15) * K, 0, .2 * K, (arm + .15 + reach * .75) * K, .22 * K, 'NAVY')
        chain.box(x * K, -(arm + .03) * K, 0, .06 * K, .06 * K, 3.62 * K, 'DARK')
    for y in (reach * .72, reach * .5):                            # weights that balance the leaf
        beam.box(0, y * K, .02 * K, (w - .5) * K, .24 * K, .18 * K, 'NAVY')
    beam.box(0, -(arm + .12) * K, .04 * K, (w - .5) * K, .16 * K, .14 * K, 'NAVY')
    for part, name, up in ((leaf, 'leaf', -.02), (beam, 'beam', 3.62), (chain, 'chain', 0)):
        o = part.finish(name, 0)
        o.matrix_world = Matrix.Translation((hinge.x * K, hinge.y * K, (z + up) * K)) @ Matrix.Rotation(atan2(u.y, u.x) - pi / 2, 4, 'Z')
        o.name = 'Drawbridge ' + name
        o['lift'], o['part'], o['arm'] = 80.0, name, arm * K
        tag(o, 'leaves')
    for k in (-1, 1):
        p = hinge + s * k * (w / 2 + .22)
        tag(solid('Drawbridge post', [(p.x - .16, p.y - .16), (p.x + .16, p.y - .16), (p.x + .16, p.y + .16), (p.x - .16, p.y + .16)], z - .3, z + 3.6, 'NAVY'), 'walls')
    p, q = hinge - s * (w / 2 + .38), hinge + s * (w / 2 + .38)
    t = u * .14
    p, q = p - t, q - t                                            # stands clear of the beams' swing
    tag(solid('Drawbridge lintel', [tuple(p - t), tuple(q - t), tuple(q + t), tuple(p + t)], z + 3.3, z + 3.6, 'NAVY'), 'walls')


def west_side():
    """Service Yard, French Battery, warehouse and covered gallery."""
    yard = ccw([(-72.0, -20.0), (-45.0, -20.0), (-30.0, -12.0), (-26.8, .4), (-26.8, 31.6), (-44.8, 31.8), (-54.6, 37.0), (-68.0, 35.2), (-72.6, 21.8)])
    tag(solid('Yard ground', yard, FOOT, YARD - .1, 'CAP'), 'ground')
    pave('Service Yard paving', [(-61.9, -9.8), (-48.6, -10.2), (-41.2, -9.6), (-41.2, 18.7), (-31, 18.7), (-31, 27.0), (-43.6, 27.4), (-43.6, 23.6),
                                 (-53.6, 14.8), (-57, 14.8), (-61.5, 19.6)], YARD, 'SETTS')
    q = curtain('Yard wall', YARD_WALL, FOOT - .4, BATTERY, 1.3, 1.0)
    cut(q, [through(-72, -6.45, 'x', 1.4, 2.3, YARD + .02, 3.5)])
    steps('River stair', -77.2, -6.45, FOOT + .02, YARD, (1, 0), 1.6, 4.4, 11)
    fit(PD, -71.0, -6.45, YARD + .02, (-1, 0), 1.4, 2.3)
    merlons('Battery battlement', YARD_WALL[:5], BATTERY, 1.4, 1.0)
    bat = ccw([(-44.8, 31.0), (-54.4, 36.0), (-67.4, 34.3), (-71.6, 21.9), (-60.6, 21.4), (-51.4, 28.6), (-44.8, 28.6)])
    tag(solid('French Battery', bat, FOOT, BATTERY - .02), 'walls')
    pave('French Battery paving', offset(bat, .4), BATTERY, 'SETTS')

    s = solid('Yard range', ccw(SHED), FOOT, 2.0)
    px0, px1, py0, py1 = RIVER_PASSAGE
    cut(s, [box('i', *r, YARD + .02, 1.3) for r in YARD_STORES] + [box('i', px0 - 2, px1 + 1, py0, py1, YARD + .02, -.3)]
        + [through(x, y, a, 1.2, 2.2, YARD + .02, 1.2) for x, y, a in YARD_DOORS])
    doors([(x, y, a, 1.2, 2.2) for x, y, a in YARD_DOORS], YARD + .02, 60)
    tag(cap(s, 1.9), 'walls')
    ring = ccw(SHED)
    parapet('Yard range parapet', ring + ring[:1], 2.0, .8, .4, False)
    for y in (-.2, 2.9, 7.6, 11.4, 16.4, 19.2):
        fit(SW, -62.3, y, YARD + 1.1, (1, 0), 1.0, 1.1)
    steps('Battery steps', -61.25, 16.7, YARD - .1, BATTERY, (0, 1), 1.3, 4.75, 19)
    tag(cap(box('River wall walk', -44.9, -26.7, 28.2, 31.9, FOOT, BATTERY)), 'walls')
    yard_things()
    base = ccw(YARD_HOUSE)
    h = solid('Yard house', base, FOOT, 1.3)
    cut(h, [solid('i', offset(base, .6), YARD + .02, .9)])
    tag(h, 'walls')
    u, v = (.75, .66), (-.66, .75)
    for a in (4.25, 8.15):                                        # living room, cooper's shop, kitchen
        p, q = [(-53.8 + u[0] * (a + d), 15.8 + u[1] * (a + d)) for d in (-.22, .22)]
        far = lambda p, d: (p[0] + v[0] * d, p[1] + v[1] * d)
        tag(solid('Yard house partition', [far(p, .3), far(q, .3), far(q, 5.7), far(p, 5.7)], YARD, .95), 'walls')
    for a in (2.0, 6.2, 10.4):
        fit(PD, -53.8 + u[0] * a, 15.8 + u[1] * a, YARD + .02, (.66, -.75), 1.1, 2.1)
    ends = [(-55.2, 18.8, 3.6), (-47.6, 25.2, 3.6)]
    near = lambda p: min(ends, key=lambda e: hypot(e[0] - p[0], e[1] - p[1]))
    eave, sl = offset(base, -.5), []
    for a, b in zip(eave, eave[1:] + eave[:1]):
        A, B = near(a), near(b)
        sl.append([(*a, 1.35), (*b, 1.35), B] + ([A] if A != B else []))
    roof('Yard house roof', sl, [tuple(ends)])

    x0, x1, y0, y1 = WAREHOUSE
    m = Parts()
    m.solid([[(x0 - .5, FOOT), (x1, FOOT), (x1, 8.6), (x0, 4.9)]], lambda x, z, i: (x * K, (y0, y1)[i] * K, z * K), 'WALL')
    w = m.finish('Warehouse', 0)
    lean = lambda z: x0 - .5 * (4.9 - z) / (4.9 - FOOT)
    cut(w, [box('i', x0 + .8, x1 - .8, y0 + .8, y1 - .8, z, z + 2.9) for z in (YARD + .02, .5)]
        + [through(x0, y, 'x', 1.5, 2.4, YARD + .02, 1.6) for y in (5.4, 13.8)]
        + [through(x1, 7.8, 'x', 1.1, 2.1, .5), box('h', -39.4, -38.0, 7.0, 12.4, -.2, .7)])
    tag(w, 'walls')
    o = join([box('p', x0 + .7, x1 - .7, 6.3, 6.6, .45, 3.45), box('p', -37.8, x1 - .7, 9.0, 9.3, .45, 3.45), box('p', -36.6, -36.3, y0 + .7, 6.4, .45, 3.45)], 'Upper partitions')
    inner = [(-35.0, 6.45, 'y', 1.0, 2.1), (-37.6, 6.45, 'y', 1.0, 2.1), (-35.0, 9.15, 'y', 1.1, 2.1)]
    cut(o, [through(*d, .5, .5) for d in inner])
    tag(o, 'walls')
    doors(inner, .5)
    steps('Warehouse stair', -38.7, 12.4, YARD + .02, .5, (0, -1), 1.3, 5.3, 17)
    roof('Warehouse roof', [[(x0 - .8, y0 - .5, 4.65), (x0 - .8, y1 + .5, 4.65), (x1 + .1, y1 + .5, 8.85), (x1 + .1, y0 - .5, 8.85)]], [])
    for y, n in ((y0, -1), (y1, 1)):                              # one window in each end wall R
        fit(SA, (x0 + x1) / 2, y, 1.9, (0, n), 1.0, 1.4)
    for y in (3.6, 8.0, 11.4, 16.0):
        fit(SA, lean(1.6), y, 1.6, (-1, 0), 1.2, 1.5)
        fit(SA, lean(-1.8), y, -1.8, (-1, 0), 1.0, 1.2)

    e = box('Gallery block', x1, -25.42, .42, 13.4, FOOT, 9.9)
    cut(e, [box('i', x1 + .8, -26.0, 1.2, 12.6, z, z + h) for z, h in ((.02, 3.8), (4.9, 3.6))]
        + [through(x1, 7.8, 'x', 1.1, 2.1, .5), through(-25.7, 5, 'x', 1.1, 2.1, .02), through(-25.7, 5, 'x', 1.1, 2.1, 4.9)])
    tag(cap(e), 'walls')
    pave('Gallery paving', rect(x1 + .3, -28.4, .8, 13.1), 9.9, 'SCREED')
    roof('Gallery roof', [[(x1 - .9, .2, 12.4), (x1 - .9, 13.7, 12.4), (-28.2, 13.7, 14.3), (-28.2, .2, 14.3)]], [])
    for i in range(6):
        y = .75 + i * 2.42
        tag(box('Gallery post', x1 + .05, x1 + .35, y, y + .3, 9.9, 12.5), 'walls')
    parapet('Gallery rail', [(x1 + .05, 13.3), (x1 + .05, .5)], 9.9, .9, .2, True, .9)
    o = box('Gallery back', -28.3, -25.42, .42, 13.4, 9.9, 14.2)
    cut(o, [box('i', -27.7, -26.0, 1.0, 12.8, 9.92, 13.6), through(-25.6, 5, 'x', 1.1, 2.1, 9.92)] + [through(-28, y, 'x', 1.2, 2.2, 9.92, .7) for y in (3.0, 7.0, 11.0)])
    tag(cap(o), 'walls')
    for y in (3.0, 7.0, 11.0):
        fit(PD, -28.3, y, 9.9, (-1, 0), 1.2, 2.2)
    steps('West stair', -30.4, -5.6, WEST, 9.9, (0, 1), 2.2, 6.0, 14)
    for x in (-31.75, -29.3):                                     # sloping side walls, R
        wedge('West stair wall', [(-5.6, WEST), (.4, WEST), (.4, 10.9), (-5.6, WEST + 1.1)], x, x + .25)


def approach():
    """Dry ditches, two bridges, ornamental outer gate, South Bastion."""
    tag(solid('Plinth', rect(-76.5, 75.5, -38, 42.0), -8.0, FOOT + .02, 'BASE'), 'ground')
    tag(box('Counterscarp', -76.1, 75.1, -37.6, OUTER_Y - 2.6, FOOT, GROUND, 'BASE'), 'ground')
    tag(box('Counterscarp', -76.1, 45.0, OUTER_Y - 2.61, OUTER_Y, FOOT, GROUND, 'BASE'), 'ground')
    pave('Approach paving', rect(-1.2, 6.2, -37.2, OUTER_Y - .1), GROUND, 'SETTS')
    tag(box('Gate abutment', OUTER_GATE[0] - 4.1, OUTER_GATE[0] + 4.1, DIVIDING_Y - 2.1, DIVIDING_Y + .9, FOOT, -.36), 'walls')
    d = curtain('Dividing wall', [(-46.0, -24.2), (-10, DIVIDING_Y - .8), (0, DIVIDING_Y), (47.4, DIVIDING_Y - .6)], FOOT, .8, 1.0, .5)
    gx, gy = OUTER_GATE
    walk = lambda x: DIVIDING_Y + (-.8 * -x / 10 if x < 0 else -.6 * x / 47.4)
    for xa, xb in ((-10, 0), (0, 47.65)):                         # walk between the two ditches, 1774 "outer wall"
        tag(cap(solid('Outer walk', [(xa, walk(xa) + .9), (xb, walk(xb) + .9), (xb, walk(xb) + 3.0), (xa, walk(xa) + 3.0)], FOOT, -.1)), 'floors')
    cut(d, [box('i', gx - 1.7, gx + 1.7, gy - 2, gy + 2.5, -.1, 3)])
    for a, b, z, w in (((3.2, OUTER_Y - .3), (gx, gy), -.35, 2.8), ((gx, gy), (INNER_GATE[0], INNER_GATE[1] - .9), -.1, 2.6)):
        a, b = Vector(a), Vector(b)
        u = (b - a).normalized()
        s = Vector((-u.y, u.x))
        a -= u * .8
        quad = lambda p, q: [tuple(p - s * w / 2), tuple(q - s * w / 2), tuple(q + s * w / 2), tuple(p + s * w / 2)]
        reach = 3.4                                               # lifting half on the outer side, fixed half within
        start = a + u * (1.6 if gy != b.y else 1.2)
        start = start if gy == b.y else a + u * 4.0
        tag(solid('Bridge deck', quad(a, start), z - .3, z, 'CAP'), 'ground')
        tag(solid('Bridge deck', quad(start + u * reach, b), z - .3, z, 'CAP'), 'ground')
        drawbridge(start, u, s, w, z, reach)
        far = start + u * (reach + .4)
        parapet('Bridge rail', [tuple(far - s * w / 2), tuple(b - s * w / 2)], z, 1.0, .2, True, .8)
        parapet('Bridge rail', [tuple(b + s * w / 2), tuple(far + s * w / 2)], z, 1.0, .2, True, .8)
        for p in (start - u * .5, start + u * (reach + .5)):
            tag(solid('Bridge pier', quad(p - u * .5, p + u * .5), FOOT, z - .29), 'ground')
    q = .6
    put(c.gate_portal(), gx, gy - .9, -.35, (0, -1), q, 'Outer portal')
    put(c.gate_relief(), gx, gy - .9, -.35 + 1.33 * 7 * q, (0, -1), q, 'Gate relief')
    p = ccw(SOUTH)
    tag(cap(solid('South Bastion', offset(p, -1.0), FOOT, .2, top=p), .1), 'walls')
    pave('South Bastion paving', [(54, -30.6), (69.6, -31.2), (69.8, -16.8), (54.0, -16.2)], .2, 'FLAGS')
    merlons('South battlement', [(46.8, -31.6), (70.6, -32.4), (71.0, -15.4)], .2, 1.2, .9)
    tag(box('South rooms base', 47.6, 53.6, -30.4, -15.2, FOOT, .19), 'walls')
    b = box('South rooms', 47.6, 53.6, -30.4, -15.2, .1, 3.2)
    cut(b, [box('i', 48.3, 52.9, y, y + 4.2, .22, 2.8) for y in (-29.7, -24.9, -20.1)]
        + [through(53.3, y, 'x', 1.1, 2.1, .22, .9) for y in (-27.6, -22.8, -18.0)]
        + [through(47.9, -19.3, 'x', 1.0, 2.1, .02, .9)])
    tag(cap(b, 3), 'walls')


def build():
    before = set(bpy.data.objects)
    court_buttress()
    for part in (ranges, hall, court, towers, outworks, west_side, approach):
        part()
        print('built', part.__name__, len(bpy.data.objects), flush=True)
    outer = [d for d in DOORS if d[1] == -.35 or d[1] == 22.4 or d[0] == 52.5]
    doors([d for d in DOORS if d not in outer], .02)
    doors(outer, .02, 80)
    doors([d for d in UPPER_DOORS if d[:2] not in ((24.0, -5.3), (42.0, -5.3), (58.35, 12.6))], 4.75)      # these three have their leaves in the outer face
    for z, ds in ((.02, HALL_DOORS), (FIRST, HALL_FIRST), (SECOND, HALL_SECOND)):
        doors(ds, z)
    doors([(*INNER_GATE, 'y', 2.0, 2.9)], .02, 80)
    bpy.context.view_layer.update()
    recess(set(bpy.data.objects) - before)
    print('recessed', len(NICHES), flush=True)
    main = bpy.data.collections.new('Elmina')
    bpy.context.scene.collection.children.link(main)
    cols = {}
    for o in set(bpy.data.objects) - before:
        lv = o.get('level', 'walls')
        if lv not in cols:
            cols[lv] = bpy.data.collections.new('Elmina ' + lv)
            main.children.link(cols[lv])
        for q in list(o.users_collection):
            q.objects.unlink(o)
        cols[lv].objects.link(o)
        soften(o)
    return main


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build()
    if os.path.exists(os.path.join(HERE, 'finishes.py')):
        import finishes
        finishes.apply()
    dg = bpy.context.evaluated_depsgraph_get()
    print('objects', len(bpy.data.objects), 'triangles',
          sum(len(o.evaluated_get(dg).data.loop_triangles) for o in bpy.data.objects if o.type == 'MESH'))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'elmina.blend'))
