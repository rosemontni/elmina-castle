"""Surveyed dimensions of the sculpture (owner: Claude). See survey/ for where the numbers come from.

Castle units: the front is 10 units wide. z = 0 is the white/black paint line on the bastions,
the gallery floor is at -0.80. Front faces -Y, gate of no return faces +Y.
"""
FLOOR = -0.80
TERRACE = 1.28      # paved bastion terraces
PARAPET = 1.68      # top of the outer walls
WALK = 1.80         # paved walk between the two arcades
ARCADE = 2.21       # top of both arcades
COURT = -0.33       # courtyard floor
STAGE = 0.335        # raised platform in front of the hall

# outer wall, counter-clockwise from the front left corner: name -> (top x, y), (paint line x, y)
OUTER = [
    ('FL_A', (-5.00, 0.00), (-5.14, -0.13)), ('FL_D', (-2.98, 0.08), (-3.12, -0.127)), ('FL_E', (-2.62, 0.56), (-2.72, 0.56)),
    ('FR_E', (2.53, 0.56), (2.70, 0.51)), ('FR_D', (3.01, 0.05), (3.18, -0.127)), ('FR_A', (5.00, 0.00), (5.13, -0.13)),
    ('FR_B', (4.94, 1.87), (5.07, 1.86)), ('FR_C', (4.42, 2.09), (4.52, 2.08)), ('BR_C', (4.33, 4.84), (4.45, 4.84)),
    ('BR_B', (4.94, 4.97), (5.10, 4.95)), ('BR_A', (5.13, 6.77), (5.23, 6.87)), ('BR_D', (3.06, 6.54), (3.04, 6.80)),
    ('BR_E', (2.89, 6.20), (2.76, 6.40)), ('BL_A', (-2.68, 6.52), (-2.71, 6.60)), ('BL_i', (-2.68, 5.60), (-2.71, 5.60)),
    ('in1', (-2.90, 5.00), (-2.90, 5.00)), ('in2', (-4.10, 4.80), (-4.10, 4.80)), ('in3', (-4.10, 2.25), (-4.10, 2.25)),
    ('FL_C', (-4.53, 2.12), (-4.56, 2.13)), ('FL_B', (-4.84, 2.05), (-4.95, 1.99)),
]
# the curtain walls beside the gate are lower than the rest
TOP_Z = {'FL_E': 1.615, 'FR_E': 1.613}
# the paint line drops on the curtain wall between the right-hand bastions (R, FR)
PAINT_Z = {'FR_C': -.085, 'BR_C': -.085, 'BR_B': -.02}
# crenels and loopholes per wall: (from, to, axis, crenels, loopholes), each (centre, height correction)
CRENELS = [
    ('BR_E', 'BL_A', 'x', ((2.40, 0), (1.68, .01), (.95, .01), (.21, .015), (-.52, .02), (-1.26, .015), (-2.02, .03)),
     ((2.10, -.01), (1.36, .01), (.62, .015), (-.13, .035), (-.90, .05), (-1.655, .06), (-2.38, .08))),
    ('BR_A', 'BR_D', 'x', ((4.44, -.015), (3.67, -.02)), ((4.82, .01), (4.08, 0), (3.41, -.02))),
    ('BR_B', 'BR_A', 'y', ((5.56, -.01), (6.22, -.01)), ((5.26, .01), (5.89, .02), (6.52, .02))),
    ('FR_C', 'BR_C', 'y', ((2.54, -.035), (3.10, -.065), (3.66, -.095), (4.23, -.115)), ((2.26, 0), (2.80, -.01), (3.38, -.05), (3.95, -.10), (4.57, -.10))),
    ('FR_A', 'FR_B', 'y', ((.60, 0), (1.28, .03)), ((.26, .05), (.92, .06), (1.59, .09))),
    ('FR_D', 'FR_A', 'x', ((3.73, -.025), (4.40, -.04)), ((3.305, .025), (4.04, .05), (4.74, .04))),
    ('FL_E', 'FR_E', 'x', ((.76, -.09), (1.145, -.09), (1.545, -.09), (1.975, -.09), (2.39, -.09), (-2.36, -.05), (-1.96, -.06)), ()),
    ('FL_A', 'FL_D', 'x', ((-4.32, -.015), (-3.69, .035)), ((-4.66, .02), (-3.98, .07), (-3.32, .09))),
    ('FL_B', 'FL_A', 'y', ((1.32, -.015), (.62, -.025)), ((1.74, .04), (.97, .03), (.27, .03))),
]
ARCH_HOLES = [('FL_D', 'FL_E'), ('FR_B', 'FR_C'), ('BR_C', 'BR_B'), ('BR_D', 'BR_E'), ('BL_A', 'BL_i')]

TOWERS = {  # x0, x1, y0, y1, top
    'TFR': (3.20, 3.95, .88, 1.63, 2.93), 'TBR': (3.44, 4.10, 5.00, 5.85, 2.90), 'TBL': (-1.68, -.87, 5.28, 6.11, 2.98),
}
ROUND = (-3.15, 4.58, .566, 3.42)
OCTAGON = [(-1.60, .97), (-1.60, .55), (-1.38, .37), (-.85, .37), (-.64, .56), (-.64, .97)]
OCT_TOP = 3.36
KEEP = (1.79, 3.38, 2.88, 3.90, 1.71)

# window and door tables: wall -> (axis of the wall normal, plane, [(kind, centre along wall, bottom z, width, height)])
S, P_, A, D, AD, AT = 'shutter_window', 'panel_window', 'arch_shutter', 'panel_door', 'arch_door', 'arch_trim'
OPENINGS = {
    'TFR+x': ('+x', 3.95, [(S, 1.235, 2.27, .27, .29), (S, 1.09, 1.50, .19, .31), (D, 1.42, 1.30, .23, .49)]),
    'TFR-y': ('-y', .88, [(S, 3.55, 2.27, .32, .29), (S, 3.59, 1.50, .23, .28)]),
    'TFR-x': ('-x', 3.20, [(S, 1.27, 2.27, .27, .28)]), 'TFR+y': ('+y', 1.63, [(D, 3.55, 1.82, .27, .49)]),
    'TBR+x': ('+x', 4.10, [(S, 5.42, 2.24, .32, .29)]), 'TBR+y': ('+y', 5.85, [(S, 3.77, 2.25, .28, .29)]),
    'TBR-x': ('-x', 3.44, [(S, 5.42, 2.24, .30, .29)]), 'TBR-y': ('-y', 5.00, [(D, 3.72, 1.82, .28, .49)]),
    'TBL+y': ('+y', 6.11, [(S, -1.28, 2.33, .35, .29)]), 'TBL+x': ('+x', -.87, [(D, 5.64, 1.83, .30, .52)]),
    'TBL-x': ('-x', -1.68, [(S, 5.70, 2.33, .30, .29), (D, 5.62, 1.30, .19, .40)]),
    'W-y': ('-y', .97, [(S, x, z, .265, .28) for x in (-.44, -.015, .415) for z in (2.02, 2.455)]),
    'W+y': ('+y', 1.72, [(S, x, z, .285, .28) for x in (.38, -.045, -.45) for z in (1.91, 2.37)]),
    'W+x': ('+x', .70, [(S, 1.155, 2.47, .20, .27), (S, 1.49, 2.47, .20, .27), (D, 1.42, 1.82, .20, .52)]),
    'V-y': ('-y', 1.02, [(S, -2.79, 1.69, .28, .33), (D, -2.33, 1.31, .31, .71), (S, -1.89, 1.69, .27, .33)]),
    'HALL+x': ('+x', -.66, [(S, y, 1.75, .30, .285) for y in (2.315, 2.815, 4.17, 4.795)] +
               [(S, y, .80, .29, .285) for y in (2.35, 2.83, 4.165, 4.80)] +
               [(AD, 1.92, .697, .31, .49), (AD, 2.575, .32, .30, .44), (AD, 4.51, .32, .30, .44), (AT, 3.505, 1.269, .35, .651)]),
    'HALL-x': ('-x', -1.55, [(S, y, z, .31, .28) for y in (2.25, 2.76, 3.415) for z in (1.70, 2.12)] + [(AT, 3.10, 1.29, .24, .34)]),
    'HALL+y': ('+y', 5.02, [(AT, -.86, 1.80, .24, .58)]),
    'G-y': ('-y', 3.90, [(S, -2.645, 1.90, .28, .28), (S, -1.85, 1.90, .28, .28)]),
    'G+y': ('+y', 5.05, [(AT, -2.175, 1.555, .37, .592), (A, -1.795, 1.80, .14, .30), (A, -1.525, 1.80, .14, .30)]),
    'VW+y': ('+y', 1.87, [(S, -2.25, 1.82, .27, .27)]),
    'I-y': ('-y', 2.02, [(AT, -3.48, 1.29, .41, .71), (AT, -3.955, 1.29, .31, .69)]),
    'COURT-y': ('+y', 1.638, [(S, x, .775, .30, .31) for x in (2.753, 2.143, 1.543, .933, .313, -.267)] +
                [(S, 1.643, -.005, .26, .30), (AT, 1.073, COURT, .22, .37), (AT, .353, COURT, .37, .80)]),
    'COURT+y': ('-y', 5.06, [(S, x, .84, .30, .30) for x in (-.245, .278, .80, 1.322, 1.845, 2.362, 2.88)] +
                [(AT, .49, COURT, .44, .82), (AD, 1.06, COURT, .38, .70), (S, 1.53, -.03, .25, .29)]),
    'COURT+x': ('-x', 3.32, [(S, 2.05, .75, .26, .34), (S, 4.62, .75, .26, .34), (S, 2.25, .0, .22, .3), (S, 4.4, .0, .22, .3)]),
    'KEEP+y': ('+y', 3.90, [(A, 3.045, .69, .21, .29), (A, 2.425, .69, .21, .29), (A, 2.085, .70, .20, .30), (S, 3.03, -.02, .22, .31), (S, 2.32, .0, .28, .31)]),
    'KEEP-y': ('-y', 2.88, [(A, 2.135, .67, .27, .37), (A, 2.48, .66, .28, .38), (A, 3.085, .65, .26, .38), (S, 3.08, -.05, .23, .28)]),
    'KEEP-x': ('-x', 1.79, [(AD, 3.39, COURT, .27, .62), (S, 3.06, .0, .17, .25), (S, 3.73, .0, .17, .25), (S, 3.06, .62, .17, .25), (S, 3.73, .62, .17, .25)]),
    'WARE-x': ('-x', -5.05, [(AT, 4.62, .87, .27, .33), (AT, 3.99, .87, .33, .33), (AT, 3.36, .87, .23, .33),
                             (A, 4.92, .08, .28, .37), (A, 3.98, .08, .26, .37), (A, 3.07, .08, .28, .37),
                             (AD, 4.47, -.09, .42, .58), (AD, 3.52, -.09, .40, .57)]),
}

# parts that are one piece of carpentry and so move together when survey/refine.py finds an offset
GROUPS = [
    ('warehouse', ('Warehouse', 'WARE-x', 'Lower shed roof')), ('gallery', ('Upper shed roof', 'Gallery', 'Crossed rail')),
    ('north wing', ('North wing', 'G+y', 'G-y')), ('west wing', ('West wing', 'V-y', 'VW+y', 'Box balcony')),
    ('front wing', ('Front wing', 'W-y', 'W+y', 'W+x')), ('octagon', ('Octagonal', 'Tower fin', 'Tower side passage')),
    ('gate wall', ('Gate wall', 'Inner gate arch', 'Gate relief', 'Portal | scalloped')), ('portal', ('Outer portal', 'Portal | carved')),
    ('hall', ('Great hall', 'Hall roof', 'HALL')), ('keep', ('Keep', 'KEEP')), ('balcony', ('Balcony',)),
    ('tower FR', ('Tower TFR', 'TFR')), ('tower BR', ('Tower TBR', 'TBR')), ('tower BL', ('Tower TBL', 'TBL')),
    ('round tower', ('Round',)), ('curved wall', ('Curved',)), ('lean-to', ('Lean-to', 'I-y')),
    ('court gate side', ('COURT+y', 'Corner doorway')), ('court front side', ('COURT-y', 'skull')),
    ('inner arcade', ('Inner arcade',)), ('arcade front', ('Outer arcade front',)), ('arcade right', ('Outer arcade right',)), ('arcade gate', ('Outer arcade gate',)),
    ('gate', ('Gate of No Return', 'gate')), ('inscription', ('title', 'dates')), ('front stair', ('Front stair',)), ('scroll', ('Scrolled wall',)),
]


def group(name):
    name = name.split('.')[0]
    for g, prefixes in GROUPS:
        if name.startswith(prefixes):
            return g
    return 'body'  # outer walls and everything standing on them: the fixed reference


# pieces fixed to a wall that does not move with them: corrected in the tables above, never shifted alone
ATTACHED = ('court gate side', 'court front side', 'arcade gate', 'arcade front', 'arcade right', 'gate', 'inscription')


def skew(x, y):
    """The gate side of the court is not parallel to the front: drawn straight, then moved to the surveyed line."""
    court, outer = .145 - .062 * x, .205 - .056 * x
    if y < 4.55:
        return y
    if y < 5.06:
        return y + court * (y - 4.55) / .51
    f = min(1, (y - 5.06) / .77)
    return y + court * (1 - f) + outer * f


SKEWED = ('Walk gate side', 'Walk right', 'Walk paving', 'Outer arcade gate', 'Inner arcade', 'Corner squinch', 'Corner doorway', 'COURT+y',
          'Courtyard', 'Stage', 'Court step', 'Corner landing')
