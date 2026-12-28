"""Lime plaster for model B (started by Claude while Codex was away). apply() runs just before saving.
1 model unit = 7 m. Matt limewash: trowel waves, worn thin patches, rain streaks, damp at the foot of the walls."""
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'model'))
import stonework

LIME = {'WALL': ((.70, .68, .62), (.50, .47, .41)), 'CAP': ((.30, .29, .27), (.17, .165, .155))}


def _lime(m, light, dark, stone=False):
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out, b, geo = n.new('ShaderNodeOutputMaterial'), n.new('ShaderNodeBsdfPrincipled'), n.new('ShaderNodeNewGeometry')
    l.new(b.outputs[0], out.inputs[0])
    b.inputs['Roughness'].default_value, b.inputs['Specular IOR Level'].default_value = .88, .2

    def noise(scale, detail, stretch=(1, 1, 1), lo=.0, hi=1.0):
        mp, t, r = n.new('ShaderNodeMapping'), n.new('ShaderNodeTexNoise'), n.new('ShaderNodeMapRange')
        mp.inputs['Scale'].default_value = stretch
        l.new(geo.outputs['Position'], mp.inputs['Vector'])
        l.new(mp.outputs[0], t.inputs['Vector'])
        t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = scale, detail
        r.inputs[1].default_value, r.inputs[2].default_value = lo, hi
        l.new(t.outputs[0], r.inputs[0])
        return r.outputs[0]

    def op(kind, a, c):
        q = n.new('ShaderNodeMath')
        q.operation = kind
        for i, v in enumerate((a, c)):
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                l.new(v, q.inputs[i])
        return q.outputs[0]
    sep, damp = n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeMapRange')
    l.new(geo.outputs['Position'], sep.inputs[0])
    l.new(sep.outputs[2], damp.inputs[0])
    damp.inputs[1].default_value, damp.inputs[2].default_value = -.25, -.76     # from 1.7 m below the court to the ditch
    dirt = op('ADD', op('MULTIPLY', noise(1.1, 8, lo=.45, hi=.75), .55), op('MULTIPLY', noise(9, 5, (1, 1, .07), .52, .8), .75))
    dirt = op('ADD', dirt, op('MULTIPLY', op('MULTIPLY', damp.outputs[0], noise(3, 6, lo=.3, hi=.7)), .9))
    mix = n.new('ShaderNodeMixRGB')
    mix.inputs[1].default_value, mix.inputs[2].default_value = (*light, 1), (*dark, 1)
    mix.use_clamp = True
    l.new(op('MINIMUM', dirt, 1), mix.inputs[0])
    l.new(mix.outputs[0], b.inputs['Base Color'])
    if stone:                                                     # the courses telegraph through the lime; where it has gone, bare stone
        rise, joint = stonework.relief(n, l, stonework.B)
        up, face = n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeMixRGB')
        l.new(geo.outputs['True Normal'], up.inputs[0])
        worn = op('MULTIPLY', op('MULTIPLY', noise(2.3, 7, lo=.58, hi=.64), op('LESS_THAN', op('ABSOLUTE', up.outputs[2], 0), .6)), .8)
        tone = n.new('ShaderNodeMixRGB')
        tone.inputs[1].default_value, tone.inputs[2].default_value = (.24, .19, .14, 1), (.46, .40, .32, 1)
        l.new(noise(16, 5, lo=.35, hi=.65), tone.inputs[0])
        l.new(worn, face.inputs[0])
        l.new(mix.outputs[0], face.inputs[1])
        l.new(tone.outputs[0], face.inputs[2])
        shade = n.new('ShaderNodeMixRGB')
        shade.inputs[2].default_value = (.10, .09, .08, 1)
        l.new(op('MULTIPLY', joint, op('ADD', .25, op('MULTIPLY', worn, .5))), shade.inputs[0])
        l.new(face.outputs[0], shade.inputs[1])
        l.new(shade.outputs[0], b.inputs['Base Color'])
        rise = op('SUBTRACT', rise, op('MULTIPLY', worn, .003))    # plaster stands proud of the bare patches
    height = op('ADD', op('MULTIPLY', noise(3.2, 3), 1.0), op('ADD', op('MULTIPLY', noise(14, 4, (1, 1, 1.8)), .45), op('MULTIPLY', noise(90, 3), .10)))
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = .7, .014
    l.new(height, bp.inputs['Height'])
    l.new(stonework.bump(n, l, rise, bp.outputs[0]) if stone else bp.outputs[0], b.inputs['Normal'])


GROUND = {   # stone size in metres (along the court, across it), joint, stone colours, joint colour, how much the joint filling has spread
    'FLAGS': ((.40, .62), .030, ((.105, .098, .088), (.25, .225, .185)), (.27, .24, .195), .68),     # Great Court, bastions: large worn flags
    'SETTS': ((.24, .30), .026, ((.15, .13, .105), (.29, .255, .205)), (.30, .25, .185), .70),       # Service Yard: small ones, half in sand
    'CELL': ((.30, .36), .045, ((.055, .046, .038), (.135, .115, .094)), (.36, .32, .255), .40),    # vaulted rooms: dark stones in pale lime
    'PEBBLES': ((.07, .11), .012, ((.045, .040, .026), (.17, .145, .075)), (.05, .045, .035), .45)}


def ground(m, size, joint, tones, filling, spread):
    """Irregular stones laid in rough rows, each with its own tone and tilt, with worn edges and sand in the joints. After photographs."""
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out, b, geo = n.new('ShaderNodeOutputMaterial'), n.new('ShaderNodeBsdfPrincipled'), n.new('ShaderNodeNewGeometry')
    l.new(b.outputs[0], out.inputs[0])

    def op(kind, a, c=0.0, d=None):
        q = n.new('ShaderNodeMath')
        q.operation = kind
        for i, v in enumerate((a, c) if d is None else (a, c, d)):
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                l.new(v, q.inputs[i])
        return q.outputs[0]

    def vec(kind, a, c):
        q = n.new('ShaderNodeVectorMath')
        q.operation = kind
        for i, v in enumerate((a, c)):
            if isinstance(v, tuple):
                q.inputs[i].default_value = v
            else:
                l.new(v, q.inputs[i])
        return q.outputs[0]

    def noise(at, scale, detail=4, lo=0.0, hi=1.0, color=False):
        t, r = n.new('ShaderNodeTexNoise'), n.new('ShaderNodeMapRange')
        l.new(at, t.inputs['Vector'])
        t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = scale, detail
        if color:
            return t.outputs[1]
        r.inputs[1].default_value, r.inputs[2].default_value = lo, hi
        l.new(t.outputs[0], r.inputs[0])
        return r.outputs[0]

    def mix(f, a, c):
        q = n.new('ShaderNodeMixRGB')
        for i, v in enumerate((f, a, c)):
            if isinstance(v, tuple):
                q.inputs[i].default_value = (*v, 1)
            elif isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                l.new(v, q.inputs[i])
        return q.outputs[0]
    at = vec('MULTIPLY', geo.outputs['Position'], (7, 7, 7))       # metres
    bend = vec('MULTIPLY', vec('SUBTRACT', noise(at, .8, 2, color=True), (.5, .5, .5)), (.5, .5, 0))
    bend = vec('ADD', bend, vec('MULTIPLY', vec('SUBTRACT', noise(at, 2.6, 2, color=True), (.5, .5, .5)), (.42 * size[0], .42 * size[1], 0)))
    fray = vec('MULTIPLY', vec('SUBTRACT', noise(at, 9, 3, color=True), (.5, .5, .5)), (.07, .07, 0))
    unit = (size[0] * size[1]) ** .5
    q = vec('MULTIPLY', vec('ADD', vec('ADD', at, bend), fray), (1 / size[0], 1 / size[1], 0))
    cell, edge = n.new('ShaderNodeTexVoronoi'), n.new('ShaderNodeTexVoronoi')
    edge.feature = 'DISTANCE_TO_EDGE'
    for v in (cell, edge):
        v.voronoi_dimensions = '2D'
        v.inputs['Scale'].default_value, v.inputs['Randomness'].default_value = 1, .82
        l.new(q, v.inputs['Vector'])
    pick = n.new('ShaderNodeSeparateColor')
    l.new(cell.outputs['Color'], pick.inputs[0])
    one, two, three = pick.outputs[0], pick.outputs[1], pick.outputs[2]
    away = op('MULTIPLY', edge.outputs['Distance'], unit)          # metres from the nearest joint
    sand = noise(at, .33, 7, .42, .68)                             # places where sand and lime lie over the stones
    wide = op('ADD', joint * .5, op('MULTIPLY', op('MULTIPLY', op('MAXIMUM', op('ADD', sand, spread - .5), 0), op('ADD', .3, two)), unit * .34))
    rim = n.new('ShaderNodeMapRange')
    rim.interpolation_type = 'SMOOTHSTEP'
    l.new(away, rim.inputs[0])
    l.new(wide, rim.inputs[1])
    l.new(op('ADD', wide, .035 if joint > .02 else .012), rim.inputs[2])
    stone = rim.outputs[0]
    tone = op('ADD', op('MULTIPLY', one, .62), op('MULTIPLY', noise(at, 5, 8, .3, .7), .38))
    color = mix(tone, *tones)
    color = mix(op('MULTIPLY', op('GREATER_THAN', three, .86), .35), color, (.22, .13, .085))      # a few reddish ones
    fill = mix(noise(at, 14, 6, .3, .7), tuple(c * .62 for c in filling), filling)
    color = mix(stone, fill, color)
    grime = op('MULTIPLY', noise(at, .55, 9, .48, .72), .55)       # damp and lichen in large soft patches
    color = mix(grime, color, (.062, .062, .050))
    l.new(color, b.inputs['Base Color'])
    rough = n.new('ShaderNodeMapRange')
    l.new(stone, rough.inputs[0])
    rough.inputs[3].default_value, rough.inputs[4].default_value = .95, .72
    l.new(rough.outputs[0], b.inputs['Roughness'])
    b.inputs['Specular IOR Level'].default_value = .3
    top = op('MULTIPLY', stone, op('ADD', .014 if joint > .02 else .008, op('MULTIPLY', two, .012)))        # metres
    top = op('ADD', top, op('MULTIPLY', op('MULTIPLY', stone, noise(at, 7, 5)), .012))
    top = op('ADD', top, op('MULTIPLY', noise(at, 60, 3), .0022))
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = 1, 1 / 7
    l.new(top, bp.inputs['Height'])
    l.new(bp.outputs[0], b.inputs['Normal'])


def screed(m):
    """Walks and roof terraces: worn grey lime screed with cracks and rain marks."""
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out, b, geo = n.new('ShaderNodeOutputMaterial'), n.new('ShaderNodeBsdfPrincipled'), n.new('ShaderNodeNewGeometry')
    l.new(b.outputs[0], out.inputs[0])
    b.inputs['Roughness'].default_value, b.inputs['Specular IOR Level'].default_value = .92, .2
    ramp, a, c, crack = n.new('ShaderNodeValToRGB'), n.new('ShaderNodeTexNoise'), n.new('ShaderNodeTexNoise'), n.new('ShaderNodeTexVoronoi')
    for t, s, d in ((a, 3.5, 10), (c, 70, 4)):
        l.new(geo.outputs['Position'], t.inputs['Vector'])
        t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = s, d
    e = ramp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = .33, (.10, .095, .083, 1), .66, (.31, .29, .255, 1)
    l.new(a.outputs[0], ramp.inputs[0])
    crack.feature, crack.voronoi_dimensions = 'DISTANCE_TO_EDGE', '2D'
    warp = n.new('ShaderNodeMixRGB')
    warp.inputs[0].default_value = .06
    l.new(geo.outputs['Position'], warp.inputs[1])
    l.new(a.outputs[1], warp.inputs[2])
    l.new(warp.outputs[0], crack.inputs['Vector'])
    crack.inputs['Scale'].default_value = 2.4
    line = n.new('ShaderNodeMapRange')
    line.inputs[2].default_value, line.inputs[3].default_value, line.inputs[4].default_value = .006, .45, 1
    l.new(crack.outputs['Distance'], line.inputs[0])
    dark = n.new('ShaderNodeMixRGB')
    dark.blend_type, dark.inputs[0].default_value = 'MULTIPLY', 1
    l.new(ramp.outputs[0], dark.inputs[1])
    l.new(line.outputs[0], dark.inputs[2])
    l.new(dark.outputs[0], b.inputs['Base Color'])
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = .5, .0012
    l.new(c.outputs[0], bp.inputs['Height'])
    l.new(bp.outputs[0], b.inputs['Normal'])


def apply():
    for name, how in GROUND.items():
        if bpy.data.materials.get(name):
            ground(bpy.data.materials[name], *how)
    if bpy.data.materials.get('SCREED'):
        screed(bpy.data.materials['SCREED'])
    for name, colors in LIME.items():
        m = bpy.data.materials.get(name)
        if m:
            _lime(m, *colors, stone=name == 'WALL')
