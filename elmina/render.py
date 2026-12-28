"""Pictures of model B in daylight, on its point of land between river and sea (owner: Claude).
  blender -b elmina/elmina.blend --python-exit-code 1 -P elmina/render.py -- OUTDIR [name ...] [--draft]
The land, river and sea are imagined after photographs; only the castle comes from the plans.
"""
import os
import sys
from math import radians

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'lib')]
sys.dont_write_bytecode = True
import bpy
from mathutils import Vector, noise

from plan import OUTER_Y
from hinges import set_lift, set_open

K = 1 / 7
FOOT, BANK, SEA = -5.2, -.6, -7.4
args = sys.argv[sys.argv.index('--') + 1:]
DRAFT = '--draft' in args
args = [a for a in args if a != '--draft']
sc = bpy.context.scene


def ramp(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def ground(x, y):
    """Height of the land in metres."""
    n = noise.fractal(Vector((x / 38, y / 38, 3)), .9, 2.1, 5)
    edge = OUTER_Y if x < 45 else OUTER_Y - 2.6
    front = 1 - ramp(edge - .9, edge + .2, y) if -76.5 < x < 75.5 else 1 - ramp(-60, -30, y)
    z = FOOT + .05 + (BANK + .04 - FOOT - .05) * front * (1 - ramp(-95, -190, y) * .55)
    away = max(0, x - 78, -80 - x, y - 44, -39 - y)                 # flat beside the walls
    z += n * 1.1 * ramp(0, 30, away)
    shore = 104 + 14 * noise.noise(Vector((y / 60, 7, 0))) + 9 * noise.noise(Vector((y / 17, 2, 0)))
    bank = -92 + 5 * noise.noise(Vector((y / 50, 11, 0)))
    z += (SEA - 5 - z) * ramp(shore - 16, shore + 34, x)
    z += (SEA - 4 - z) * (1 - ramp(bank - 9, bank, x))
    z += (SEA + 6 + 5 * n - z) * (1 - ramp(-175, -150, x))           # town bank beyond the river
    far = 150 + 16 * noise.noise(Vector((x / 60, 5, 1)))
    return z + (SEA - 5 - z) * ramp(far, far + 60, y)


def material(name, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = rough
    return nt, b, nt.nodes.new, nt.links.new


def land():
    xs = [-420 + 10 * i for i in range(28)] + [-140 + 1.6 * i for i in range(188)] + [161 + 14 * i for i in range(10)]
    ys = [-420 + 12 * i for i in range(20)] + [-180 + 1.6 * i for i in range(70)] + [-68 + .8 * i for i in range(50)] + [-28 + 2.4 * i for i in range(90)] + [190 + 14 * i for i in range(14)]
    vs = [(x * K, y * K, ground(x, y) * K) for y in ys for x in xs]
    w = len(xs)
    me = bpy.data.meshes.new('Land')
    me.from_pydata(vs, [], [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(ys) - 1) for i in range(w - 1)])
    me.shade_smooth()
    o = bpy.data.objects.new('Land', me)
    sc.collection.objects.link(o)
    nt, b, N, L = material('Land', .95)
    geo, wide, fine = N('ShaderNodeNewGeometry'), N('ShaderNodeTexNoise'), N('ShaderNodeTexNoise')
    wide.inputs['Scale'].default_value, wide.inputs['Detail'].default_value = .55, 9
    fine.inputs['Scale'].default_value, fine.inputs['Detail'].default_value = 9, 8
    for t in (wide, fine):
        L(geo.outputs['Position'], t.inputs['Vector'])
    sep, low, mul, edge, mix, tone, bump = (N(k) for k in ('ShaderNodeSeparateXYZ', 'ShaderNodeMapRange', 'ShaderNodeMath', 'ShaderNodeValToRGB', 'ShaderNodeMix', 'ShaderNodeMix', 'ShaderNodeBump'))
    L(geo.outputs['Position'], sep.inputs[0])
    L(sep.outputs['Z'], low.inputs['Value'])
    low.inputs['From Min'].default_value, low.inputs['From Max'].default_value = (SEA + 1.0) * K, (SEA + 3.2) * K
    mul.operation = 'MULTIPLY'
    L(low.outputs[0], mul.inputs[0]); L(wide.outputs[0], mul.inputs[1])
    edge.color_ramp.elements[0].position, edge.color_ramp.elements[1].position = .46, .58
    L(mul.outputs[0], edge.inputs[0])
    mix.data_type = tone.data_type = 'RGBA'
    mix.inputs[6].default_value, mix.inputs[7].default_value = (.44, .32, .19, 1), (.115, .135, .045, 1)
    L(edge.outputs[0], mix.inputs[0])
    tone.blend_type, tone.inputs[0].default_value = 'OVERLAY', .55
    L(mix.outputs[2], tone.inputs[6]); L(fine.outputs[0], tone.inputs[7]); L(tone.outputs[2], b.inputs['Base Color'])
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .5, .05
    L(fine.outputs[0], bump.inputs['Height']); L(bump.outputs[0], b.inputs['Normal'])
    me.materials.append(bpy.data.materials['Land'])


def water():
    """Sea and river: colour goes from sand green to blue with depth; surf where the land rises."""
    xs = [-60000, -9000, -1500, -900, -500, -300] + [-200 + 2.5 * i for i in range(181)] + [320, 500, 900, 2500, 9000, 60000]
    ys = [-60000, -9000, -2500, -900, -500] + [-400 + 4 * i for i in range(191)] + [420, 600, 900, 2500, 9000, 60000]
    w = len(xs)
    me = bpy.data.meshes.new('Water')
    me.from_pydata([(x * K, y * K, SEA * K) for y in ys for x in xs], [], [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(ys) - 1) for i in range(w - 1)])
    a = me.attributes.new('depth', 'FLOAT', 'POINT')
    k = 0
    for y in ys:
        for x in xs:
            a.data[k].value = min(1, max(0, (SEA - ground(x, y)) / 5)) if abs(x) < 400 and -420 < y < 380 else 1
            k += 1
    b_ = me.attributes.new('surf', 'FLOAT', 'POINT')
    k = 0
    for y in ys:
        for x in xs:
            b_.data[k].value = ramp(60, 95, x) + ramp(90, 130, y)
            k += 1
    o = bpy.data.objects.new('Water', me)
    sc.collection.objects.link(o)
    nt, b, N, L = material('Water', .07)
    depth, surf, col, wave, swell, tex, bump, bump2 = (N(k) for k in ('ShaderNodeAttribute', 'ShaderNodeAttribute', 'ShaderNodeValToRGB', 'ShaderNodeTexNoise', 'ShaderNodeTexWave', 'ShaderNodeNewGeometry', 'ShaderNodeBump', 'ShaderNodeBump'))
    depth.attribute_name, surf.attribute_name = 'depth', 'surf'
    e = col.color_ramp.elements
    e[0].color, e[1].color = (.20, .24, .16, 1), (.012, .060, .085, 1)
    e.new(.35).color = (.045, .15, .145, 1)
    L(depth.outputs['Fac'], col.inputs[0])
    wave.inputs['Scale'].default_value, wave.inputs['Detail'].default_value = 5, 7
    swell.inputs['Scale'].default_value, swell.inputs['Distortion'].default_value, swell.inputs['Detail'].default_value = .32, 5, 3
    for t in (wave, swell):
        L(tex.outputs['Position'], t.inputs['Vector'])
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .35, .04
    bump2.inputs['Strength'].default_value, bump2.inputs['Distance'].default_value = .4, .06
    L(wave.outputs[0], bump.inputs['Height']); L(swell.outputs['Fac'], bump2.inputs['Height']); L(bump.outputs[0], bump2.inputs['Normal']); L(bump2.outputs[0], b.inputs['Normal'])
    near, band, broken, foam, mix = N('ShaderNodeMapRange'), N('ShaderNodeMath'), N('ShaderNodeMath'), N('ShaderNodeValToRGB'), N('ShaderNodeMix')
    near.inputs['From Min'].default_value, near.inputs['From Max'].default_value, near.inputs['To Min'].default_value, near.inputs['To Max'].default_value = .02, .6, 1.25, 0
    L(depth.outputs['Fac'], near.inputs['Value'])
    band.operation = broken.operation = 'MULTIPLY'
    L(near.outputs[0], band.inputs[0]); L(surf.outputs['Fac'], band.inputs[1])
    L(band.outputs[0], broken.inputs[0]); L(wave.outputs[0], broken.inputs[1])
    foam.color_ramp.elements[0].position, foam.color_ramp.elements[1].position = .36, .56
    L(broken.outputs[0], foam.inputs[0])
    mix.data_type = 'RGBA'
    mix.inputs[7].default_value = (.82, .85, .83, 1)
    L(foam.outputs[0], mix.inputs[0]); L(col.outputs[0], mix.inputs[6]); L(mix.outputs[2], b.inputs['Base Color'])
    me.materials.append(bpy.data.materials['Water'])


def earth():
    """The display base gives way to real ground."""
    for o in bpy.data.objects:
        if o.name.startswith('Plinth'):
            o.hide_render = True
        elif o.name.startswith('Counterscarp'):
            o.data.materials.clear()
            o.data.materials.append(bpy.data.materials['Land'])


def sky(height, turn, strength=.32):
    w = bpy.data.worlds.new('Day')
    sc.world = w
    w.use_nodes = True
    t = w.node_tree.nodes.new('ShaderNodeTexSky')
    kinds = [i.identifier for i in t.bl_rna.properties['sky_type'].enum_items]
    t.sky_type = next(k for k in ('MULTIPLE_SCATTERING', 'NISHITA', 'SINGLE_SCATTERING') if k in kinds)
    t.sun_elevation, t.sun_rotation, t.sun_size = radians(height), radians(turn), radians(1.2)
    t.sun_intensity = .55
    for k, v in (('air_density', 1.1), ('aerosol_density', 1.6), ('dust_density', 1.6), ('ozone_density', 1.3)):
        if hasattr(t, k):
            setattr(t, k, v)
    bg = w.node_tree.nodes['Background']
    w.node_tree.links.new(t.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = strength


SHOTS = {  # eye, target in metres, lens, sun height, sun turn, exposure, doors open, bridges up
    'day-above': ((-70, -86, 92), (-1, 2, 0), 38, 34, 128, -2.25, .3, 0),
    'day-court': ((23, 15.2, 4.6), (0, 9.6, 6.2), 21, 46, 98, -2.15, .5, 0),
    'day-stair': ((39.0, 12.9, 28.7), (1.2, 9.8, 3.5), 27, 40, 62, -2.2, .3, 0),      # the view of the sculpture's courtyard picture
    'day-bridge': ((-8, -50, 4.2), (7, -12, 5.2), 30, 32, 128, -2.35, .5, .45),
    'day-sea': ((176, -66, 30), (12, 4, 0), 44, 26, 112, -2.3, .3, 0),
    'day-west': ((-104, -64, 46), (-22, 4, 0), 42, 38, 160, -2.3, .4, 0),
}


def setup():
    land(); water(); earth()
    sc.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'OPTIX'
    p.get_devices()
    for d in p.devices:
        d.use = d.type == 'OPTIX'
    c = sc.cycles
    c.device, c.use_denoising, c.denoiser, c.use_adaptive_sampling = 'GPU', True, 'OPENIMAGEDENOISE', True
    c.max_bounces, c.sample_clamp_indirect = 8, 6
    c.samples, c.adaptive_threshold = (48, .06) if DRAFT else (384, .015)
    sc.render.resolution_x, sc.render.resolution_y = (1200, 750) if DRAFT else (3200, 2000)
    sc.view_settings.view_transform, sc.view_settings.look = 'AgX', 'AgX - Medium High Contrast'
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 94
    cam = bpy.data.objects.new('Day camera', bpy.data.cameras.new('Day camera'))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.clip_start, cam.data.clip_end = .02, 12000
    return cam


if __name__ == '__main__':
    cam = setup()
    for name in args[1:] or SHOTS:
        eye, at, lens, high, turn, exposure, doors, up = SHOTS[name]
        sky(high, turn)
        sc.view_settings.exposure = exposure
        set_open(doors)
        set_lift(up)
        cam.location = Vector(eye) * K
        cam.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = lens
        sc.render.filepath = os.path.join(args[0], name + '.jpg')
        bpy.ops.render.render(write_still=True)
