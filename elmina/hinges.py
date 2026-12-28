"""Turns doors and shutters of model B: set_open(share, chooser). 0 is shut, 1 fully open (owner: Claude)."""
from math import pi

import bpy
from mathutils import Matrix


def set_open(share, choose=lambda o: True):
    n = 0
    for o in bpy.data.objects:
        if 'hinge' in o and choose(o):
            if 'rest' not in o:                                    # angle built into the pose, in the wall's own frame
                o['rest'] = 1
                base = o.matrix_world @ Matrix.Rotation(-o['turn'] * pi / 180, 4, 'Z')
                o['built'] = [v for row in base for v in row]
            m = Matrix([o['built'][i:i + 4] for i in range(0, 16, 4)])
            o.matrix_world = m @ Matrix.Rotation(o['open_sign'] * share * o['open_max'] * pi / 180, 4, 'Z')
            n += 1
    return n
