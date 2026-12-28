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
    'ROOF':         ((0.088, 0.0125, 0.0125),   0.30,  0.10,  0.22),  # oxblood roof battens and boards
    'GROUT':        ((0.135, 0.150, 0.150),     0.42,  0.20,  0.12),  # paving background
    'STONE_YELLOW': ((0.820, 0.460, 0.190),     0.40,  0.10,  0.00),
    'STONE_PINK':   ((0.780, 0.330, 0.250),     0.40,  0.10,  0.00),
    'STONE_MAROON': ((0.110, 0.022, 0.024),     0.40,  0.10,  0.00),
    'STREAK_ORANGE':((0.560, 0.170, 0.045),     0.40,  0.10,  0.00),  # brush streaks on yellow
    'STREAK_RED':   ((0.480, 0.095, 0.070),     0.40,  0.10,  0.00),  # brush streaks on pink
    'STREAK_ROSE':  ((0.330, 0.110, 0.110),     0.40,  0.10,  0.00),  # brush streaks on maroon
    'FLAGS':        ((0.200, 0.185, 0.165),     0.90,  0.00,  0.00),  # real castle: see ground() in finishes.py
    'SETTS':        ((0.230, 0.200, 0.165),     0.90,  0.00,  0.00),
    'SCREED':       ((0.260, 0.245, 0.215),     0.90,  0.00,  0.00),
    'CELL':         ((0.110, 0.095, 0.080),     0.90,  0.00,  0.00),
    'PEBBLES':      ((0.085, 0.075, 0.050),     0.90,  0.00,  0.00),
    'LETTER_RED':   ((0.480, 0.010, 0.016),     0.35,  0.00,  0.00),
    'LETTER_BLACK': ((0.010, 0.010, 0.012),     0.35,  0.00,  0.00),
}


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
        bp.inputs['Distance'].default_value = 0.005
        l.new(add.outputs[0], bp.inputs['Height'])
        l.new(bp.outputs[0], b.inputs['Normal'])
    return m
