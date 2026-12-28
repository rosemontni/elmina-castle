"""Elmina Castle, coordinates in metres (owner: Claude). The single source for every size in model B.

Frame: X runs from the hall to the sea, Y away from the entrance side, Z up.
Origin: hall's court face, on the inner face of the entrance range, at the floor of the Great Court.

Sources
  T  J. F. Trenks, ground plan 1774, Nationaal Archief VEL0779A (its scale bar gives .0995 m per reading unit)
  T2 The same surveyor's detail sheets of 1774 in the same archive: VEL0779C yard and French Battery, D two batteries and the
     new building, E and G sea batteries, F bridges and outer wall (Atlas of Mutual Heritage ids 1229 to 1233);
     VEL0779B sea wall widened 1782 to 1783 (id 1228). T2 laid on O agrees within about 2 m.
  P  Photographs on Wikimedia Commons, listed in SOURCES.md
  O  OpenStreetMap footprint, ODbL, turned to the long axis (its y + 2.0)
  U  Plan from laser scans of 2017 and 2018, University of Rochester and University of Ghana (link in SOURCES.md), scaled on the
     Great Court and read to about .3 m; it shows an upper level of the present building
  Z  Zamani Project: plan, sections and views of the present building, read against their scale bars
Evidence: M measured on a scaled drawing, R read from an image, I imagined.
"""
S = .0995


def t(u, v):
    """Reading on the 1774 plan to metres."""
    return round((v - 320) * S, 2), round((u - 325) * S, 2)


def room(u0, u1, v0, v1):
    (x0, y0), (x1, y1) = t(u0, v0), t(u1, v1)
    return x0, x1, y0, y1


# Floor levels: Z, section B2 and the outside views, to about .5 m (M)
COURT, STAGE, BASTION, WALK, WEST = 0, 1.7, 5.3, 8.9, 7.6
YARD, BATTERY, LEDGE, REAR = -3.0, .9, 4.4, 4.6
GROUND, FOOT = -.6, -5.2
FIRST, SECOND = 4.7, 9.3                       # hall floors, R from the window rows
HALL_EAVE, HALL_RIDGE = 13.6, 16.2             # M Z
WING_EAVE, WING_RIDGE = 16.2, 18.0             # entrance wing, M Z
WEST_EAVE, WEST_RIDGE = 13.8, 16.0             # arcaded west wing, M Z
NORTH_EAVE, NORTH_RIDGE = 13.4, 16.6           # north wing, M Z
OCT_TOP, ROUND_TOP = 17.8, 18.1                # M Z

# The three ranges round the Great Court: x0, x1, y0, y1 (M: O and Z outside, T inside)
FRONT = (0, 58.8, -5.7, 0)                     # outer face U: the ledge in front of it runs to y -7.6
REAR_R = (-11.2, 58.8, 22.1, 28.7)
EAST = (52.2, 58.8, -7.4, 28.7)

# Ground-floor rooms by their 1774 number: x0, x1, y0, y1 (M T)
ROOMS = {
    '6': room(283, 318, 357, 427), '8': room(283, 318, 433, 648), '14': room(283, 318, 666, 768),
    '16': room(283, 318, 791, 840), '17': room(281, 333, 852, 902), '18': room(338, 363, 852, 902),
    '19': room(368, 410, 852, 902), '20': room(414, 533, 852, 902), '21': room(541, 592, 852, 902),
    '37': room(554, 605, 216, 266), '34': room(554, 602, 274, 531), '31': room(554, 597, 539, 724),
    '29': room(556, 595, 730, 771), '28': room(557, 594, 778, 824), '27': room(556, 593, 830, 842),
    '69': room(283, 322, 78, 312), '64': room(321, 443, 78, 132), '63': room(451, 523, 90, 237),
    '53': room(331, 443, 246, 266), '54': room(451, 521, 246, 266), '52': room(331, 416, 274, 312),
    '49': room(421, 437, 274, 312), '51': room(442, 521, 274, 312), '55': room(331, 443, 138, 238)}
for _k in ('6', '8', '14', '16'):              # the present range is deeper than in 1774 (O, Z)
    _x0, _x1, _, _y1 = ROOMS[_k]
    ROOMS[_k] = _x0, _x1, -4.8, _y1
# The small court has the same size on T and U, but lies 1.2 m further from the hall on U; T draws room 53 only 2.0 m wide.
ROOMS.update({'53': (-8.7, -5.5, .6, 11.7), '54': (-8.7, -6.2, 12.5, 19.5), '55': (-19.6, -9.2, .6, 11.7),
              '64': (-24.7, -20.2, .6, 11.7), '63': (-24.5, -9.7, 12.5, 19.5)})          # x M U, y M T
# Rooms 31 and 33/34, measured again on a larger scan of T by two independent readings: 31 is 19.2 by 4.6 m (M). The holding room beneath takes the
# middle size of the simulation, 25.6 by 4.7 m: from the wall of 29 to the far foot of stair 32 (R). On the upper floor the wall between 31 and 33 stays.
UPPER_ROOMS = {'31': (21.15, 40.35, 22.7, 27.3), '34': (-4.58, 20.68, 22.7, 27.4)}
ROOMS.update({'31': (14.75, 40.35, 22.7, 27.4), '34': (-4.58, 14.3, 22.7, 27.4)})
VAULTED = ('8', '14', '16', '17', '18', '19', '20', '21', '34', '31', '29', '28', '53')   # barrel vaults: one measured (U, about 4 m wide), the others after photographs (R, which room is I)
RANGE_ROOMS = ('6', '8', '14', '16', '17', '18', '19', '20', '21', '37', '34', '31', '29', '28', '27')
HALL_ROOMS = ('69', '64', '63', '53', '54', '52', '49', '51')
# Upper rooms of the hall today (M U). The scan shows one level; the model gives both upper floors the same walls (I).
UP = {
    'front south': (-4.7, -.9, .3, 8.5), 'front middle': (-4.7, -.9, 9.3, 11.2), 'cabinet': (-4.8, -1.4, 11.7, 12.8), 'front north': (-5.2, -1.6, 13.2, 19.3),
    'closet': (-8.6, -5.5, .3, 2.3), 'back room': (-8.8, -5.6, 2.8, 11.4), 'back north': (-8.8, -6.3, 12.0, 19.3),
    'north cross': (-12.2, -9.6, 12.0, 19.3), 'north inner': (-24.5, -12.8, 12.0, 15.1), 'north outer': (-24.5, -12.8, 15.6, 19.2),
    'west south': (-24.9, -20.1, .3, 6.9), 'west north': (-24.9, -20.1, 7.3, 11.2), 'long room': (-24.8, -6.6, -4.9, -.65), 'corner room': (-5.1, -.8, -4.9, -1.0)}

# Doors: x, y, axis of passage, width, height (places M T, heights R)
DOORS = [
    (6.9, -5.3, 'y', 2.0, 2.9), (9.4, -.35, 'y', 2.0, 2.9),                      # inner gate, room 6, Great Court
    (20.7, -.35, 'y', 1.3, 2.2), (31.8, -.35, 'y', 1.3, 2.2), (51.0, -.35, 'y', 1.1, 2.0),
    (33.5, -3.5, 'x', 1.3, 2.2),
    (52.5, 2.6, 'x', 1.2, 2.2), (52.5, 17.5, 'x', 1.2, 2.2),                     # court to the sea range
    (55.2, 1.05, 'y', 1.1, 2.1), (55.2, 4.05, 'y', 1.1, 2.1), (55.2, 8.7, 'y', 1.1, 2.1), (55.2, 21.1, 'y', 1.1, 2.1),
    (20.2, 22.4, 'y', 1.3, 2.2), (32.6, 22.4, 'y', 1.3, 2.2), (3.0, 22.4, 'y', 1.3, 2.2), (47.2, 22.4, 'y', 1.1, 2.1),
    (14.5, 25.2, 'x', 1.3, 2.2), (40.5, 25.2, 'x', 1.1, 2.1), (45.2, 25.2, 'x', 1.1, 2.1),
    (50.5, 25.2, 'x', 1.0, 2.0), (-5.0, 25.2, 'x', 1.2, 2.1),
    (38.0, 27.7, 'y', .9, 2.1)]                                                  # towards the Gate of No Return
# Upper floor of the ranges: doors between rooms (I) and to court stairs, ledge and terrace
UPPER_DOORS = [(20.9, 25.2, 'x', 1.3, 2.2)] + [d for d in DOORS if d[2] == 'x' and d[0] not in (52.5, 14.5) or d[0] == 55.2] + [
    (10.9, -3.5, 'x', 1.1, 2.1), (45.75, -3.5, 'x', 1.1, 2.1), (52.3, -3.0, 'x', 1.1, 2.1), (52.4, 24.5, 'x', 1.0, 2.1),
    (20.7, -.35, 'y', 1.2, 2.2), (31.8, -.35, 'y', 1.2, 2.2), (20.2, 22.4, 'y', 1.2, 2.2), (32.6, 22.4, 'y', 1.2, 2.2),
    (24.0, -5.3, 'y', 1.1, 2.2), (42.0, -5.3, 'y', 1.6, 2.7), (58.35, 12.6, 'x', 1.1, 2.1)]
# Court stairs to the upper rooms, 1774 key 9, 11, 30, 32: door x, side of the court, foot x on the left, foot x on the right (None: no flight)
COURT_STAIRS = [(20.7, 0, 15.4, None), (31.8, 0, 27.2, 36.4), (20.2, 1, 15.0, None), (32.6, 1, 28.0, 37.2)]
HALL_DOORS = [                                  # ground floor
    (-8.95, 6.2, 'x', 2.2, 2.8), (-8.95, 1.6, 'x', 1.0, 2.1), (-8.95, 10.8, 'x', 1.0, 2.1), (-5.05, 3.0, 'x', 1.1, 2.1), (-5.4, 16.0, 'x', 1.1, 2.1), (-7.6, 12.1, 'y', 1.0, 2.1),
    (-2.7, 9.35, 'y', 1.0, 2.1), (-2.7, 11.35, 'y', 1.0, 2.1), (-14.5, .15, 'y', 1.1, 2.1), (-11.3, 12.1, 'y', 2.4, 2.7), (-14.0, 12.1, 'y', 1.0, 2.1), (-16.3, 12.1, 'y', 1.0, 2.1),
    (-9.2, 16, 'x', 1.2, 2.1), (-22.0, 12.1, 'y', 1.2, 2.1), (-25.0, 5, 'x', 1.1, 2.1), (-7.4, .15, 'y', 1.1, 2.1)]
_BOTH = [                                       # both upper floors: R U where the scan shows an opening, else I
    (-2.8, 8.9, 'y', 1.1, 2.1), (-2.8, 11.45, 'y', 1.1, 2.1), (-3.2, 13.0, 'y', 1.0, 2.1), (-5.15, 4.9, 'x', 1.2, 2.1), (-7.1, 2.55, 'y', 1.0, 2.1),
    (-7.9, 11.7, 'y', 1.0, 2.1), (-9.2, 16.0, 'x', 1.1, 2.1), (-12.5, 13.2, 'x', 1.1, 2.1), (-12.5, 16.8, 'x', 1.1, 2.1), (-18.5, 15.35, 'y', 1.1, 2.1),
    (-22.0, 11.6, 'y', 1.1, 2.1), (-22.0, 7.1, 'y', 1.1, 2.1), (-22.5, -.2, 'y', 1.1, 2.1), (-5.85, -2.9, 'x', 1.1, 2.1), (-2.8, -.35, 'y', 1.1, 2.1),
    (-7.4, -.2, 'y', 1.0, 2.1), (-25.1, 5, 'x', 1.1, 2.1)]
_GALLERY = [(-18.6, -.05, 'y', 1.1, 2.1), (-18.6, 11.85, 'y', 1.1, 2.1), (-19.9, 5.5, 'x', 1.4, 2.2)]
HALL_FIRST = _BOTH + _GALLERY + [(-7.5, 19.9, 'y', 1.1, 2.1)]
HALL_SECOND = _BOTH + _GALLERY + [(-8.95, 1.25, 'x', .9, 2.0), (-14.8, -5.3, 'y', 1.3, 2.3)]          # balcony; from the arcade into the government rooms
COURT_GALLERY = (-19.6, -17.1)                 # x of the gallery on four pillars across the small court, M U, key 57
LEDGE_STEPS = (-17.4, -14.0)                   # x of the steps from the bastion to the arcade, M U, key 1 to 3
SPIRAL = (-5.7, 10.4, 1.55)                     # winding stair in its apse, M T
HALL_ARCADE = (-19.9, 5.5, 'x', 6.4, 2.9)      # arcade of the Inner Court, M U
HALL_FRONT = (-.4, 10.4)                       # doorway behind the double stair, M T

KEEP = (32.7, 52.3, 6.2, 13.7, 7.9, 9.6)       # x0, x1, y0, y1 M T O; eave, ridge R
ROUND = (-27.4, 17.4, 2.6, 3.8, 7.4)           # centre and radius M U; radius and top of the curved base Z
OCTAGON = [(-4.2, -5.4), (-4.2, -7.9), (-1.4, -10.6), (2.3, -10.4), (4.9, -7.4), (4.9, -5.4)]  # M U
TOWERS = {'rear left': (-6.2, 0, 22.1, 28.7, 14.0), 'rear right': (52.6, 59.1, 21.9, 28.9, 13.8),
          'front right': (52.6, 59.1, -5.9, 1.2, 14.2)}                          # plan M U, height M Z

# Outworks (M: O corrected with Z). Paths keep the castle on their left.
SEA_WALL = [(48.6, -12.9), (71.0, -14.6), (68.9, 1.2), (69.0, 22.6), (71.2, 38.2), (50.2, 36.4), (50.2, 31.9)]
WEST_PATH = [(-32.6, .4), (-35.2, -8.2), (-46.0, -20.2), (-27.2, -17.2), (-17.0, -15.6)]
WEST_BASTION = WEST_PATH + [(-17.0, -7.6), (-25.4, -7.6), (-25.4, .4)]
YARD_WALL = [(-26.6, 31.8), (-44.8, 32.0), (-54.6, 37.2), (-68.1, 35.4), (-72.8, 21.8), (-71.4, -20.2), (-72.6, -30.4)]
SOUTH = [(46.8, -31.6), (70.6, -32.4), (71.0, -14.6), (52.0, -12.9)]
SHED = [(-71.0, -18.4), (-49.8, -19.3), (-49.4, -10.7), (-62.6, -10.2), (-62.0, 21.3), (-69.4, 21.6)]
YARD_HOUSE = [(-60.4, 19.8), (-56.4, 15.2), (-53.8, 15.8), (-44.3, 24.2), (-44.6, 27.6), (-51.2, 27.6)]
WAREHOUSE = (-40.4, -32.4, 1.4, 18.4)

# Service Yard, 1774 (M T2, places within about 1 m; heights I)
YARD_STORES = [(-68.8, -63.4, -10.6, -8.4), (-68.8, -63.4, -4.6, 1.9), (-68.8, -63.4, 2.4, 9.2), (-68.8, -63.4, 9.8, 20.6),   # river range
               (-68.8, -60.4, -17.9, -11.8), (-59.8, -55.9, -17.9, -11.8), (-55.3, -50.9, -17.9, -11.8)]                    # west range
RIVER_PASSAGE = (-69.3, -62.0, -7.7, -5.2)     # passage to the stair down to the river
YARD_DOORS = [(-62.8, -9.5, 'x'), (-62.8, -2.3, 'x'), (-62.8, 4.2, 'x'), (-62.8, 13.8, 'x'), (-61.6, -11.2, 'y'), (-57.7, -11.2, 'y'), (-53.2, -11.2, 'y')]
DOVECOTE, CISTERN_STAIR, YARD_WELL = (-55.4, 5.5), (-50.4, -2.1), (-50.0, 6.2)
COMPASS = (-47.0, -13.4, 2.2)                  # compass of stones laid in the ground, M T2 moved 2 m clear of the bastion; it survives (P)

# The way in: outer bridge, outer gate in the dividing wall, inner bridge, inner gate
DIVIDING_Y, OUTER_Y, CURTAIN_Y = -20.6, -30.4, -7.6
OUTER_GATE, INNER_GATE = (4.6, DIVIDING_Y), (6.9, CURTAIN_Y)
NO_RETURN_X = 38.0                             # the door in range 31 is M T, its line through the outer wall is I
