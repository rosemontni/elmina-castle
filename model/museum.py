"""The gallery floor, walls and lamps as they stand in the photograph from the front right (view FR of survey/cameras.json).

Boards, walls and lamps are read from that photograph. Each lamp's place comes from the shadows of the barrier: a line from the tip of a
post's shadow through the top of the post leads to the lamp. Same units as environment.py; one unit is about 32 cm.
"""
from math import cos, pi, sin
from random import Random

import bpy

from environment import FLOOR, material

BOARD, SEAM = .332, -1.873                                          # width of a board, and the place of one seam
LEFT = (-29.6, 4.65, 17.6)                                          # strong lamp far to the left; two posts and the edge of its light agree
RIGHT = ((7.5, 10.3, 16.5), (8.3, 10.5, 16.5))                      # two lamps side by side, almost above the right-hand rope
# Strength of each lamp. The places of the others are the points of a grid under the ceiling that a fit to the photograph chose.
LAMPS = ((LEFT, .085), (RIGHT[0], .016), (RIGHT[1], .016), ((-22, -6, 16.5), .070), ((-22, 17, 16.5), .060), ((-11, -13, 16.5), .028), ((-11, 17, 16.5), .049),
         ((-3, 17, 16.5), .083), ((5, 17, 16.5), .026), ((12, -13, 16.5), .115),
         ((0, 36, 16.5), .055), ((-34, 34, 16.5), .030), ((-9, 11, 16.5), .012))      # the rooms behind, and the walls around the doorway
WARM = (1.10, .985, .86)


def boards():
    m, b = material('boards', (.5, .3, .15), .34)
    tree = m.node_tree
    N, L = tree.nodes.new, tree.links.new
    uv, tone = N('ShaderNodeTexCoord'), N('ShaderNodeAttribute')
    tone.attribute_name = 'Tone'

    def grain(scale, detail, warp=0.0):
        s, n = N('ShaderNodeVectorMath'), N('ShaderNodeTexNoise')
        s.operation, s.inputs[1].default_value = 'MULTIPLY', scale
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Distortion'].default_value = 1, detail, warp
        L(uv.outputs['UV'], s.inputs[0]); L(s.outputs[0], n.inputs[0])
        return n.outputs[0]

    fine, wide = grain((1.6, 95, 1), 8), grain((.35, 13, 1), 3, .6)
    rings, wave = N('ShaderNodeVectorMath'), N('ShaderNodeTexWave')   # long curved lines of a board cut across the rings
    rings.operation, rings.inputs[1].default_value = 'MULTIPLY', (.10, 5.5, 1)
    wave.bands_direction = 'Y'
    wave.inputs['Scale'].default_value, wave.inputs['Distortion'].default_value, wave.inputs['Detail'].default_value, wave.inputs['Detail Scale'].default_value = 1.5, 9, 2, .7
    L(uv.outputs['UV'], rings.inputs[0]); L(rings.outputs[0], wave.inputs['Vector'])
    f = N('ShaderNodeMath')
    f.operation = 'MULTIPLY_ADD'
    f.inputs[1].default_value = .16
    L(wave.outputs['Fac'], f.inputs[0]); L(fine, f.inputs[2])
    g = N('ShaderNodeMath')
    g.operation = 'MULTIPLY_ADD'
    g.inputs[1].default_value = .55
    L(wide, g.inputs[0]); L(f.outputs[0], g.inputs[2])
    c = N('ShaderNodeMath')
    c.operation = 'MULTIPLY_ADD'
    c.inputs[1].default_value, c.inputs[2].default_value = .44, -.12
    L(g.outputs[0], c.inputs[0])
    t = N('ShaderNodeMath')
    t.operation = 'ADD'
    L(c.outputs[0], t.inputs[0]); L(tone.outputs['Fac'], t.inputs[1])
    ramp = N('ShaderNodeValToRGB')
    e = ramp.color_ramp.elements
    e[0].color, e[1].color = (.420, .150, .048, 1), (1, .595, .265, 1)
    k = e.new(.5)
    k.color = (.765, .372, .138, 1)
    L(t.outputs[0], ramp.inputs[0]); L(ramp.outputs[0], b.inputs['Base Color'])
    bump = N('ShaderNodeBump')
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .16, .0016
    L(fine, bump.inputs['Height']); L(bump.outputs[0], b.inputs['Normal'])
    return m


def mesh(name, verts, faces, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def build():
    rng = Random(1482)
    x0, x1, y0, y1 = -62, 16, -16, 64
    dark, _ = material('seams', (.10, .042, .017), .8)
    mesh('Museum seams', [(x, y, FLOOR - .006) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [(0, 1, 2, 3)], dark)
    verts, faces, uvs, tones = [], [], [], []
    first = int((y0 - SEAM) / BOARD)
    for r in range(first, int((y1 - SEAM) / BOARD)):
        y, x = SEAM + r * BOARD, x0 - rng.uniform(0, 9)
        while x < x1:
            n = rng.uniform(2.6, 7) if rng.random() < .45 else rng.uniform(6, 13)
            off, turn = (rng.uniform(0, 90), rng.uniform(0, 90)), rng.choice((-1, 1))
            faces.append(tuple(range(len(verts), len(verts) + 4)))
            for a, b in ((0, 0), (n - .004, 0), (n - .004, BOARD - .0022), (0, BOARD - .0022)):
                verts.append((x + a, y + b, FLOOR))
                uvs.append((off[0] + a, off[1] + turn * b))
            tones.append(max(-.30, min(.34, rng.gauss(0, .135))))
            x += n
    ob = mesh('Museum boards', verts, faces, boards())
    layer = ob.data.uv_layers.new()
    for loop, q in zip(layer.data, uvs):
        loop.uv = q
    ob.data.attributes.new('Tone', 'FLOAT', 'FACE').data.foreach_set('value', tones)

    paint, _ = material('wall paint', (.80, .755, .685), .75)
    gap, _ = material('gap under the walls', (.035, .028, .022), .9)

    def wall(name, pts, top=16, low=.10):
        """A closed wall through the points, on a dark gap as in the gallery."""
        n = len(pts)
        for part, mat, a, b in ((name, paint, FLOOR + low, top), (name + ' gap', gap, FLOOR, FLOOR + low)):
            if b > a:
                mesh(part, [(x, y, z) for z in (a, b) for x, y in pts], [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)] + [tuple(range(n, 2 * n))], mat)
    wall('Partition', [(-19.5, 7.91), (-17.26, 7.91), (-16.8, 18.4), (-19.5, 18.4)])
    wall('Back wall', [(x0, 19.4), (-19.5, 19.4), (-19.5, 18.4), (-6.39, 18.26), (-6.36, 19.66), (-19.5, 20.4), (x0, 20.4)])
    wall('Right wall', [(.84, 18.6), (16, 18.2), (16, 19.8), (.84, 19.9)])
    wall('Far wall', [(x0, 62), (16, 62), (16, 63), (x0, 63)])
    wall('Left edge', [(-14.2, .62), (-14, .62), (-14, -14), (-14.2, -14)], low=0)      # out of the picture; it ends the light of the left lamp


def lights():
    for place, w in LAMPS:
        lamp(place, w * 60 * (place[0] ** 2 + (place[1] - 3) ** 2 + place[2] ** 2), .28 if place in (LEFT, *RIGHT) else 2.4, WARM)      # the others stand for several lamps each


def lamp(place, power=1000, size=.28, color=(1, 1, 1)):
    d = bpy.data.lights.new('Museum lamp', 'POINT')
    d.energy, d.shadow_soft_size, d.color = power, size, color
    o = bpy.data.objects.new('Museum lamp', d)
    o.location = place
    bpy.context.scene.collection.objects.link(o)
    return o
