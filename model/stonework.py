"""Stone courses under the paint (owner: Claude). A height field in model units, so the light finds real slopes.

Read from photos 163514130 (light court: courses, staggered upright joints), 163601473 (courtyard: open cracks,
filler ridges) and 163611393 (corner tower: ridges, dents). Course height .47 is one and a third shutters.
web/relief.js holds the same pattern for the browser: change both together.
"""
A = dict(course=.47, length=1.25, shift=.13, wobble=.010, width=.0055, depth=.0024, ridge=.0022, block=.0, lumps=.0011, keep=.57, upright=.15)
B = dict(course=.078, length=.17, shift=0, wobble=.005, width=.0048, depth=.0034, ridge=.0, block=.0022, lumps=.0022, keep=.36, upright=1.0)


def relief(n, l, p):
    """Returns (height, joint) sockets: height in model units, joint 0..1 where the crack is open."""
    def op(kind, *v):
        q = n.new('ShaderNodeMath')
        q.operation = kind
        for i, x in enumerate(v):
            if isinstance(x, (int, float)):
                q.inputs[i].default_value = x
            else:
                l.new(x, q.inputs[i])
        return q.outputs[0]
    geo, pos, nor = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeSeparateXYZ')
    l.new(geo.outputs['Position'], pos.inputs[0])
    l.new(geo.outputs['True Normal'], nor.inputs[0])

    def noise(scale, detail, stretch=(1, 1, 1)):
        mp, t = n.new('ShaderNodeMapping'), n.new('ShaderNodeTexNoise')
        mp.inputs['Scale'].default_value = stretch
        l.new(geo.outputs['Position'], mp.inputs['Vector'])
        t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = scale, detail
        l.new(mp.outputs[0], t.inputs['Vector'])
        return t.outputs[0]

    def rand(a, b=0.0):
        c, w = n.new('ShaderNodeCombineXYZ'), n.new('ShaderNodeTexWhiteNoise')
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)):
                c.inputs[i].default_value = x
            else:
                l.new(x, c.inputs[i])
        l.new(c.outputs[0], w.inputs['Vector'])
        return w.outputs['Value']
    unit = p['course'] / .47                                                       # noise sizes follow the blocks
    side = op('GREATER_THAN', op('ABSOLUTE', nor.outputs[0]), op('ABSOLUTE', nor.outputs[1]))
    along = op('ADD', op('MULTIPLY', side, pos.outputs[1]), op('MULTIPLY', op('SUBTRACT', 1, side), pos.outputs[0]))
    z = op('ADD', op('ADD', pos.outputs[2], p['shift']), op('MULTIPLY', op('SUBTRACT', noise(3 / unit, 5), .5), p['wobble'] * 4))
    u = op('ADD', along, op('MULTIPLY', op('SUBTRACT', noise(4 / unit, 5), .5), p['wobble'] * 3))
    row = op('FLOOR', op('DIVIDE', z, p['course']))
    dz = op('MULTIPLY', op('SUBTRACT', .5, op('ABSOLUTE', op('SUBTRACT', op('FRACT', op('DIVIDE', z, p['course'])), .5))), p['course'])
    x = op('ADD', op('DIVIDE', u, p['length']), op('ADD', op('MULTIPLY', row, .5), op('MULTIPLY', rand(row), .45)))
    col = op('FLOOR', x)
    du = op('MULTIPLY', op('SUBTRACT', .5, op('ABSOLUTE', op('SUBTRACT', op('FRACT', x), .5))), p['length'])
    edge = op('FLOOR', op('ADD', x, .5))
    du = op('ADD', du, op('GREATER_THAN', rand(op('ADD', row, 7.3), edge), p['upright']))   # some uprights are filled flush
    d = op('MINIMUM', dz, du)
    shown = op('MINIMUM', op('MAXIMUM', op('MULTIPLY', op('SUBTRACT', noise(2.6 / unit, 3), p['keep']), 9), .12), 1)
    upright = op('LESS_THAN', op('ABSOLUTE', nor.outputs[2]), .6)
    crack = op('MAXIMUM', op('SUBTRACT', 1, op('DIVIDE', d, p['width'])), 0)
    crack = op('MULTIPLY', op('MULTIPLY', op('SMOOTH_MIN', crack, .8, .2), shown), upright)
    h = op('MULTIPLY', crack, -p['depth'])
    if p['ridge']:                                                                 # filler squeezed out beside the joint
        r = op('MAXIMUM', op('SUBTRACT', 1, op('DIVIDE', op('ABSOLUTE', op('SUBTRACT', d, p['width'] * 2.2)), p['width'] * 1.8)), 0)
        h = op('ADD', h, op('MULTIPLY', op('MULTIPLY', op('MULTIPLY', r, op('GREATER_THAN', noise(6, 4), .60)), upright), p['ridge']))
        s = op('MAXIMUM', op('SUBTRACT', noise(9, 3, (1, 1, 5)), .69), 0)          # short level scars all over the wall
        h = op('ADD', h, op('MULTIPLY', op('MINIMUM', op('MULTIPLY', s, 14), 1), .0012))
        h = op('ADD', h, op('MULTIPLY', op('POWER', noise(15, 2), 7), -.012))      # a few dents, half filled with paint
    if p['block']:                                                                 # each stone sits a little proud or shy
        h = op('ADD', h, op('MULTIPLY', op('MULTIPLY', rand(row, col), upright), p['block']))
    h = op('ADD', h, op('MULTIPLY', noise(3.4 / unit, 3), p['lumps'] * 3))
    h = op('ADD', h, op('MULTIPLY', noise(15 / unit, 3, (1, 1, 3)), p['lumps'] * .35))
    return h, crack


def bump(n, l, height, before=None):
    b = n.new('ShaderNodeBump')
    b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = 1, 1
    l.new(height, b.inputs['Height'])
    if before:
        l.new(before, b.inputs['Normal'])
    return b.outputs[0]
