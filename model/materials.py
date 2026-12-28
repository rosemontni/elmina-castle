"""Shared materials (owner: Claude). Usage: from materials import mat; obj.data.materials.append(mat('WALL'))

Walls carry a thick coat of gloss enamel that rounds the edges and fills the joints; the roofs are dull. Read from photos
163355556, 163611393 and 163601473.
Colours are linear RGB. The procedural bump uses world position, so apply no UVs.
"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stonework

SPEC = {
    #  name          linear rgb                 rough  bump   mottling
    'WALL':         ((0.700, 0.750, 0.800),     0.40,  0.03,  0.06),
    'CAP':          ((0.205, 0.225, 0.230),     0.36,  0.25,  0.14),  # grey tops of walls, steps, tower roofs
    'BASE':         ((0.006, 0.005, 0.005),     0.30,  0.30,  0.20),  # black skirt
    'NAVY':         ((0.006, 0.008, 0.034),     0.24,  0.25,  0.25),  # shutters, doors, arch trim
    'DARK':         ((0.004, 0.004, 0.006),     0.70,  0.00,  0.00),  # inside of openings
    'ROOF':         ((0.076, 0.0205, 0.0160),   0.62,  0.35,  0.22),  # oxblood roof battens and boards
    'GROUT':        ((0.135, 0.150, 0.150),     0.42,  0.20,  0.12),  # paving background
    'STONE_YELLOW': ((0.820, 0.460, 0.190),     0.40,  0.10,  0.00),
    'STONE_PINK':   ((0.780, 0.330, 0.250),     0.40,  0.10,  0.00),
    'STONE_MAROON': ((0.110, 0.022, 0.024),     0.40,  0.10,  0.00),
    'STREAK_ORANGE':((0.560, 0.170, 0.045),     0.40,  0.10,  0.00),  # brush streaks on yellow
    'STREAK_RED':   ((0.480, 0.095, 0.070),     0.40,  0.10,  0.00),  # brush streaks on pink
    'STREAK_ROSE':  ((0.330, 0.110, 0.110),     0.40,  0.10,  0.00),  # brush streaks on maroon
    'LETTER_RED':   ((0.480, 0.010, 0.016),     0.35,  0.00,  0.00),
    'LETTER_BLACK': ((0.010, 0.010, 0.012),     0.35,  0.00,  0.00),
}


WOOD = ('WALL', 'CAP', 'ROOF', 'NAVY')
COAT = {'WALL': (.85, .16, .020), 'CAP': (.45, .24, .014)}   # thick enamel: weight and roughness of the gloss, radius it gives an edge


def seams(n, l, before, name):
    """Plank joints with broken filler ridges, runs of paint and small dents, as in photo 163425388."""
    def op(kind, a, b=None, c=None):
        q = n.new('ShaderNodeMath')
        q.operation = kind
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                l.new(v, q.inputs[i])
        return q.outputs[0]

    def noise(scale, detail, stretch=(1, 1, 1)):
        geo, mp, t = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeMapping'), n.new('ShaderNodeTexNoise')
        mp.inputs['Scale'].default_value = stretch
        l.new(geo.outputs['Position'], mp.inputs['Vector'])
        t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = scale, detail
        l.new(mp.outputs[0], t.inputs['Vector'])
        return t.outputs[0]
    height = op('MULTIPLY', noise(2.6, 3), .9)                                   # planed timber is never flat
    height = op('ADD', height, op('MULTIPLY', noise(28, 2, (1, 1, 7)), .10))     # brush drag
    height = op('ADD', height, op('MULTIPLY', op('POWER', noise(15, 2), 6), -.8 if name in COAT else -2.2))  # dents, filled where the paint is thick
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = .55
    bp.inputs['Distance'].default_value = .012
    l.new(height, bp.inputs['Height'])
    l.new(before.outputs[0], bp.inputs['Normal'])
    return bp


def clay(n, l, b, geo, noise):
    """Roof paint: dull, thick and lumpy, so light breaks into specks; red shifting to orange clay (photo 163514130)."""
    def height(scale, detail, size, before):
        q = n.new('ShaderNodeBump')
        q.inputs['Strength'].default_value, q.inputs['Distance'].default_value = 1, size
        l.new(noise(scale, detail), q.inputs['Height'])
        l.new(before, q.inputs['Normal'])
        return q.outputs[0]
    edge = n.new('ShaderNodeBevel')
    edge.samples, edge.inputs['Radius'].default_value = 6, .011
    lumps = height(14, 2, .0075, edge.outputs[0])
    peel = height(60, 2, .0030, lumps)
    l.new(height(60, 2, .0009, lumps), b.inputs['Normal'])
    l.new(peel, b.inputs['Coat Normal'])
    b.inputs['Specular IOR Level'].default_value = .25
    b.inputs['Coat Roughness'].default_value = .34
    glint = n.new('ShaderNodeMapRange')                            # the shine survives in patches only
    glint.inputs[1].default_value, glint.inputs[2].default_value, glint.inputs[4].default_value = .44, .70, .20
    l.new(noise(11, 4), glint.inputs[0])
    l.new(glint.outputs[0], b.inputs['Coat Weight'])
    tone, hue = n.new('ShaderNodeMapRange'), n.new('ShaderNodeMixRGB')
    tone.inputs[1].default_value, tone.inputs[2].default_value = .38, .66
    l.new(noise(4, 3), tone.inputs[0])
    hue.inputs[1].default_value, hue.inputs[2].default_value = (.066, .0175, .0145, 1), (.090, .0255, .0185, 1)
    l.new(tone.outputs[0], hue.inputs[0])
    turn, worn, rub = n.new('ShaderNodeVectorMath'), n.new('ShaderNodeMapRange'), n.new('ShaderNodeMapRange')
    turn.operation = 'DOT_PRODUCT'                                 # sharp arrises rubbed back to a paler clay
    l.new(edge.outputs[0], turn.inputs[0])
    l.new(geo.outputs['Normal'], turn.inputs[1])
    worn.inputs[1].default_value, worn.inputs[2].default_value, worn.inputs[4].default_value = .99, .80, .6
    l.new(turn.outputs['Value'], worn.inputs[0])
    rub.inputs[1].default_value, rub.inputs[2].default_value = .50, .62
    l.new(noise(20, 5), rub.inputs[0])
    q, pale = n.new('ShaderNodeMath'), n.new('ShaderNodeMixRGB')
    q.operation = 'MULTIPLY'
    l.new(worn.outputs[0], q.inputs[0])
    l.new(rub.outputs[0], q.inputs[1])
    l.new(q.outputs[0], pale.inputs[0])
    l.new(hue.outputs[0], pale.inputs[1])
    pale.inputs[2].default_value = (.27, .125, .080, 1)
    l.new(pale.outputs[0], b.inputs['Base Color'])


def mat(name):
    m = bpy.data.materials.get(name)
    if m:
        return m
    rgb, rough, bump, mottle = SPEC[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*rgb, 1)
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    b = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    if not bump and not mottle:
        return m
    geo = n.new('ShaderNodeNewGeometry')

    def noise(scale, detail, stretch=(1, 1, 1)):
        mp = n.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = stretch
        l.new(geo.outputs['Position'], mp.inputs['Vector'])
        t = n.new('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value = scale
        t.inputs['Detail'].default_value = detail
        l.new(mp.outputs[0], t.inputs['Vector'])
        return t.outputs[0]

    if mottle:
        mix = n.new('ShaderNodeMixRGB')
        mix.blend_type = 'MULTIPLY'
        mix.inputs[1].default_value = (*rgb, 1)
        ramp = n.new('ShaderNodeValToRGB')
        lo = 1 - mottle
        ramp.color_ramp.elements[0].position = 0.3
        ramp.color_ramp.elements[0].color = (lo, lo, lo, 1)
        ramp.color_ramp.elements[1].position = 0.65
        ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
        l.new(noise(1.3, 6), ramp.inputs[0])
        mix.inputs[0].default_value = 1
        l.new(ramp.outputs[0], mix.inputs[2])
        l.new(mix.outputs[0], b.inputs['Base Color'])
    if bump:
        # soft filler lumps plus fine horizontal brush drag
        add = n.new('ShaderNodeMath')
        add.operation = 'ADD'
        l.new(noise(7, 4), add.inputs[0])
        l.new(noise(16, 3, (1, 1, 3)), add.inputs[1])
        bp = n.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump
        bp.inputs['Distance'].default_value = 0.012
        l.new(add.outputs[0], bp.inputs['Height'])
        out = bp.outputs[0]
        if name in COAT:                                           # paint rounds outer edges and gathers in inner corners
            weight, gloss, radius = COAT[name]
            edge, thick = n.new('ShaderNodeBevel'), n.new('ShaderNodeMapRange')
            edge.samples = 6
            thick.inputs[3].default_value, thick.inputs[4].default_value = radius * .3, radius * 1.7
            l.new(noise(5, 3), thick.inputs[0])
            l.new(thick.outputs[0], edge.inputs['Radius'])
            l.new(edge.outputs[0], bp.inputs['Normal'])
        if name == 'WALL':
            height, joint = stonework.relief(n, l, stonework.A)
            out = stonework.bump(n, l, height, out)
            dark = n.new('ShaderNodeMixRGB')                       # an open crack holds shadow
            dark.inputs[2].default_value = (.10, .10, .10, 1)
            q = n.new('ShaderNodeMath')
            q.operation, q.inputs[1].default_value = 'MULTIPLY', .35
            l.new(joint, q.inputs[0])
            l.new(q.outputs[0], dark.inputs[0])
            l.new(b.inputs['Base Color'].links[0].from_socket, dark.inputs[1])
            l.new(dark.outputs[0], b.inputs['Base Color'])
        elif name in WOOD:
            out = seams(n, l, bp, name).outputs[0]
        l.new(out, b.inputs['Normal'])
        if name in COAT:
            b.inputs['Coat Weight'].default_value, b.inputs['Coat Roughness'].default_value = weight, gloss
            wave = n.new('ShaderNodeBump')                         # the surface of the coat: slow waves and long sags, no pits
            wave.inputs['Strength'].default_value, wave.inputs['Distance'].default_value = .5, .012
            both = n.new('ShaderNodeMath')
            both.operation = 'ADD'
            l.new(noise(3.2, 2), both.inputs[0])
            l.new(noise(8, 2, (1, 1, .35)), both.inputs[1])
            l.new(both.outputs[0], wave.inputs['Height'])
            l.new(edge.outputs[0], wave.inputs['Normal'])
            l.new(wave.outputs[0], b.inputs['Coat Normal'])
            turn, bead, some = n.new('ShaderNodeVectorMath'), n.new('ShaderNodeMapRange'), n.new('ShaderNodeMapRange')
            turn.operation = 'DOT_PRODUCT'                         # white beads where paint has gathered along an edge
            l.new(edge.outputs[0], turn.inputs[0])
            l.new(geo.outputs['Normal'], turn.inputs[1])
            bead.inputs[1].default_value, bead.inputs[2].default_value = .99, .80
            l.new(turn.outputs['Value'], bead.inputs[0])
            some.inputs[1].default_value, some.inputs[2].default_value = .47, .60
            l.new(noise(22, 5), some.inputs[0])
            q, white = n.new('ShaderNodeMath'), n.new('ShaderNodeMixRGB')
            q.operation = 'MULTIPLY'
            l.new(bead.outputs[0], q.inputs[0])
            l.new(some.outputs[0], q.inputs[1])
            l.new(q.outputs[0], white.inputs[0])
            l.new(b.inputs['Base Color'].links[0].from_socket, white.inputs[1])
            white.inputs[2].default_value = (.86, .88, .90, 1)
            l.new(white.outputs[0], b.inputs['Base Color'])
        elif name == 'ROOF':
            clay(n, l, b, geo, noise)
        if name in WOOD:
            # brushed enamel: gloss changes from stroke to stroke
            rr = n.new('ShaderNodeMapRange')
            rr.inputs[3].default_value, rr.inputs[4].default_value = rough - .06, rough + .24
            l.new(noise(9, 5, (1, 1, 5)), rr.inputs[0])
            l.new(rr.outputs[0], b.inputs['Roughness'])
    return m
