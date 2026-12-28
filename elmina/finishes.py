"""Lime plaster for model B (started by Claude while Codex was away). apply() runs just before saving.
1 model unit = 7 m. Matt limewash: trowel waves, worn thin patches, rain streaks, damp at the foot of the walls."""
import bpy

LIME = {'WALL': ((.70, .68, .62), (.50, .47, .41)), 'CAP': ((.30, .29, .27), (.17, .165, .155))}


def _lime(m, light, dark):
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
    height = op('ADD', op('MULTIPLY', noise(3.2, 3), 1.0), op('ADD', op('MULTIPLY', noise(14, 4, (1, 1, 1.8)), .45), op('MULTIPLY', noise(90, 3), .10)))
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = .7, .014
    l.new(height, bp.inputs['Height'])
    l.new(bp.outputs[0], b.inputs['Normal'])


def apply():
    for name, colors in LIME.items():
        m = bpy.data.materials.get(name)
        if m:
            _lime(m, *colors)
