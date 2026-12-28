"""Shared materials (owner: Claude). Usage: from materials import mat; obj.data.materials.append(mat('WALL'))

All materials are gloss enamel paint on carved wood, as on the sculpture.
Colours are linear RGB. The procedural bump uses world position, so apply no UVs.
"""
import bpy

SPEC = {
    #  name          linear rgb                 rough  bump   mottling
    'WALL':         ((0.600, 0.655, 0.690),     0.34,  0.10,  0.10),
    'CAP':          ((0.205, 0.225, 0.230),     0.36,  0.25,  0.14),  # grey tops of walls, steps, tower roofs
    'BASE':         ((0.006, 0.005, 0.005),     0.30,  0.30,  0.20),  # black skirt
    'NAVY':         ((0.006, 0.008, 0.034),     0.24,  0.25,  0.25),  # shutters, doors, arch trim
    'DARK':         ((0.004, 0.004, 0.006),     0.70,  0.00,  0.00),  # inside of openings
    'ROOF':         ((0.088, 0.0125, 0.0125),   0.24,  0.40,  0.22),  # oxblood roof battens and boards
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
    height = op('ADD', height, op('MULTIPLY', op('POWER', noise(15, 2), 6), -2.2))  # dents
    if name == 'WALL':
        geo, sep = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeSeparateXYZ')
        l.new(geo.outputs['Position'], sep.inputs[0])
        z = op('ADD', sep.outputs[2], op('MULTIPLY', noise(1.7, 2), .035))
        d = op('ABSOLUTE', op('SUBTRACT', op('FRACT', op('DIVIDE', z, .47)), .5))  # board height .47
        line = op('SUBTRACT', 1, op('MULTIPLY', d, 95))
        line = op('MAXIMUM', line, 0)
        broken = op('GREATER_THAN', noise(3.4, 4, (1, 1, .2)), .5)
        height = op('ADD', height, op('MULTIPLY', op('MULTIPLY', line, broken), .55))
        runs = op('MAXIMUM', op('SUBTRACT', noise(11, 2, (1, 1, .1)), .62), 0)
        height = op('ADD', height, op('MULTIPLY', runs, 1.6))
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = .55
    bp.inputs['Distance'].default_value = .012
    l.new(height, bp.inputs['Height'])
    l.new(before.outputs[0], bp.inputs['Normal'])
    return bp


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
        out = bp
        if name in WOOD:
            out = seams(n, l, bp, name)
        l.new(out.outputs[0], b.inputs['Normal'])
        if name in WOOD:
            # brushed enamel: gloss changes from stroke to stroke
            rr = n.new('ShaderNodeMapRange')
            rr.inputs[3].default_value, rr.inputs[4].default_value = rough - .06, rough + .24
            l.new(noise(9, 5, (1, 1, 5)), rr.inputs[0])
            l.new(rr.outputs[0], b.inputs['Roughness'])
    return m
