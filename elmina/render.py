"""Pictures of model B in daylight, on its point of land between river and sea (owner: Claude).
  blender -b elmina/elmina.blend --python-exit-code 1 -P elmina/render.py -- OUTDIR [name ...] [--draft]
The castle comes from the plans. Shore and river follow a map of 1799 and the hill radar heights of 2000 (terrain.py); beaches and plants are imagined.
"""
import os
import sys
from math import cos, pi, radians, sin
from random import Random

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, 'lib')]
sys.dont_write_bytecode = True
import bpy
from mathutils import Vector, noise

from plan import OUTER_Y
from hinges import set_lift, set_open
from terrain import BARE, SEA, inland, radar

K = 1 / 7
FOOT, BANK = -5.2, -.6
args = sys.argv[sys.argv.index('--') + 1:]
DRAFT = '--draft' in args
PLAIN = '--plain' in args                                           # without the sculpture's title and dates, which run to 1872
args = [a for a in args if a not in ('--draft', '--plain')]
sc = bpy.context.scene


def ramp(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def ground(x, y):
    """Height of the land in metres."""
    n = noise.fractal(Vector((x / 38, y / 38, 3)), .9, 2.1, 5)
    edge = OUTER_Y if x < 45 else OUTER_Y - 2.6
    front = 1 - ramp(edge - .9, edge + .2, y) if -76.5 < x < 75.5 else 1 - ramp(-60, -30, y)
    z = FOOT + .05 + (BANK + .04 - FOOT - .05) * front
    away = max(0, x - 78, -80 - x, y - 44, -39 - y)                 # flat beside the walls
    z += n * 1.1 * ramp(0, 30, away)
    wide = SEA + max(1.4, radar(x, y) * BARE) + n * .7
    z += (wide - z) * ramp(18, 75, away)
    d = inland(x, y) + 2.2 * noise.noise(Vector((x / 23, y / 23, 5))) + .8 * noise.noise(Vector((x / 6, y / 6, 2)))
    if d <= 0:
        return SEA + max(-5, d * (.3 - .13 * max(ramp(10, 40, x), ramp(-20, 60, y))))     # the bed: steep in the river, flatter in the sea
    edge = SEA + (.13 if x > 60 or y > 55 else .30) * d + .012 * d * d      # beach to the sea, a steeper bank to the river
    if away <= 0:
        return z
    return z + (min(z, edge) - z) * ramp(0, 4, away)


def material(name, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = rough
    return nt, b, nt.nodes.new, nt.links.new


def land():
    xs = [-1500, -1200, -1000, -860] + [-760 + 7 * i for i in range(89)] + [-140 + 1.6 * i for i in range(188)] + [161 + 14 * i for i in range(10)]
    ys = [-1500, -1200, -950, -780] + [-640 + 10 * i for i in range(46)] + [-180 + 1.6 * i for i in range(70)] + [-68 + .8 * i for i in range(50)] + [-28 + 2.4 * i for i in range(90)] + [190 + 10 * i for i in range(34)] + [560, 700, 900]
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
    mix.inputs[7].default_value = (.165, .160, .062, 1)
    import life                                                     # worn ground: paths, lanes, the place before the entrance
    spot, pic, some, mid, dry, soil, trod, worn, bare, less = (N(k) for k in ('ShaderNodeMapping', 'ShaderNodeTexImage', 'ShaderNodeTexNoise', 'ShaderNodeValToRGB', 'ShaderNodeMix', 'ShaderNodeMix', 'ShaderNodeMix', 'ShaderNodeMix', 'ShaderNodeMath', 'ShaderNodeMath'))
    x0, y0, x1, y1 = life.BOX
    spot.inputs['Location'].default_value = (-x0 / (x1 - x0), -y0 / (y1 - y0), 0)
    spot.inputs['Scale'].default_value = (7 / (x1 - x0), 7 / (y1 - y0), 0)
    pic.image, pic.extension = bpy.data.images.load(os.path.abspath(life.FILE), check_existing=True), 'CLIP'
    pic.image.colorspace_settings.name = 'Non-Color'
    L(geo.outputs['Position'], spot.inputs[0]); L(spot.outputs[0], pic.inputs[0]); L(geo.outputs['Position'], some.inputs['Vector'])
    some.inputs['Scale'].default_value, some.inputs['Detail'].default_value = 2.6, 9
    mid.color_ramp.elements[0].position, mid.color_ramp.elements[1].position = .42, .64
    L(some.outputs[0], mid.inputs[0])
    for m in (dry, soil, trod, worn):
        m.data_type = 'RGBA'
    dry.inputs[6].default_value, dry.inputs[7].default_value = (.44, .32, .19, 1), (.300, .225, .115, 1)      # sand, then dry grass on it
    bare.operation = less.operation = 'MULTIPLY'
    L(mid.outputs[0], bare.inputs[0]); L(low.outputs[0], bare.inputs[1]); L(bare.outputs[0], dry.inputs[0])
    L(dry.outputs[2], mix.inputs[6])
    L(edge.outputs[0], mix.inputs[0])
    trod.inputs[6].default_value, trod.inputs[7].default_value = (.330, .200, .112, 1), (.235, .135, .073, 1)
    L(mid.outputs[0], trod.inputs[0])
    less.name, less.inputs[1].default_value = 'Wear', 0              # furnish.py raises it: the paths belong to the furnishings
    L(pic.outputs[0], less.inputs[0]); L(less.outputs[0], worn.inputs[0]); L(mix.outputs[2], worn.inputs[6]); L(trod.outputs[2], worn.inputs[7])
    tone.blend_type, tone.inputs[0].default_value = 'OVERLAY', .55
    L(worn.outputs[2], tone.inputs[6]); L(fine.outputs[0], tone.inputs[7]); L(tone.outputs[2], b.inputs['Base Color'])
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .5, .05
    L(fine.outputs[0], bump.inputs['Height']); L(bump.outputs[0], b.inputs['Normal'])
    me.materials.append(bpy.data.materials['Land'])


def rocks():
    """Boulders where the map of 1799 marks rocks off the seaward point, and a few along the sea wall. Their number and shape are imagined."""
    rng, vs, fs = Random(1799), [], []
    ball = [(sin(pi * (i + .5) / 9) * cos(2 * pi * j / 14), sin(pi * (i + .5) / 9) * sin(2 * pi * j / 14), cos(pi * (i + .5) / 9)) for i in range(9) for j in range(14)]
    skin = [(i * 14 + j, i * 14 + (j + 1) % 14, (i + 1) * 14 + (j + 1) % 14, (i + 1) * 14 + j) for i in range(8) for j in range(14)]
    n = 0
    while n < 330:
        x, y = (rng.gauss(82, 9), rng.gauss(88, 13)) if n < 250 else (rng.uniform(76, 92), rng.uniform(-30, 66))
        d = inland(x, y)
        if not -9 < d < 3.5 or n >= 250 and rng.random() < .6:
            continue
        n += 1
        r = min(2.1 if n <= 250 else .9, (.45 if n <= 250 else .28) * rng.paretovariate(1.6))
        size, seed, turn = Vector((r * rng.uniform(.8, 1.5), r * rng.uniform(.8, 1.3), r * rng.uniform(.45, .8))), rng.uniform(0, 99), rng.uniform(0, 6.3)
        z, k = ground(x, y) + r * .1, len(vs)
        for p in ball:
            q = Vector(p)
            q = Vector((round(q.x * 1.6) / 1.6 * .35 + q.x * .65, round(q.y * 1.6) / 1.6 * .35 + q.y * .65, q.z)) * (1 + .45 * noise.noise(q * 1.3 + Vector((seed, 0, 0))) + .14 * noise.noise(q * 4 + Vector((seed, 3, 0))))
            a, b = q.x * size.x, q.y * size.y
            vs.append(((x + a * cos(turn) - b * sin(turn)) * K, (y + a * sin(turn) + b * cos(turn)) * K, (z + q.z * size.z) * K))
        fs += [tuple(k + i for i in f) for f in skin] + [tuple(k + j for j in range(14))[::-1], tuple(k + 8 * 14 + j for j in range(14))]
    me = bpy.data.meshes.new('Rocks')
    me.from_pydata(vs, [], fs)
    me.shade_smooth()
    o = bpy.data.objects.new('Rocks', me)
    sc.collection.objects.link(o)
    nt, b, N, L = material('Rocks', .8)
    geo, sep, wet, t, col, mix, bump = (N(k) for k in ('ShaderNodeNewGeometry', 'ShaderNodeSeparateXYZ', 'ShaderNodeMapRange', 'ShaderNodeTexNoise', 'ShaderNodeValToRGB', 'ShaderNodeMix', 'ShaderNodeBump'))
    L(geo.outputs['Position'], sep.inputs[0]); L(geo.outputs['Position'], t.inputs['Vector']); L(sep.outputs['Z'], wet.inputs['Value'])
    t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = 7, 9
    wet.inputs['From Min'].default_value, wet.inputs['From Max'].default_value = (SEA + .3) * K, (SEA + 1.1) * K
    col.color_ramp.elements[0].color, col.color_ramp.elements[1].color = (.075, .060, .048, 1), (.235, .190, .145, 1)
    col.color_ramp.elements[0].position, col.color_ramp.elements[1].position = .35, .68
    L(t.outputs[0], col.inputs[0])
    mix.data_type = 'RGBA'
    mix.inputs[6].default_value = (.022, .020, .017, 1)
    L(wet.outputs[0], mix.inputs[0]); L(col.outputs[0], mix.inputs[7]); L(mix.outputs[2], b.inputs['Base Color'])
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = .7, .03
    L(t.outputs[0], bump.inputs['Height']); L(bump.outputs[0], b.inputs['Normal'])
    me.materials.append(bpy.data.materials['Rocks'])


def water():
    """Sea and river: colour goes from sand green to blue with depth; surf where the land rises."""
    xs = [-60000, -9000, -1500, -900] + [-700 + 10 * i for i in range(50)] + [-200 + 2.5 * i for i in range(181)] + [320, 500, 900, 2500, 9000, 60000]
    ys = [-60000, -9000, -2500, -900] + [-640 + 10 * i for i in range(24)] + [-400 + 4 * i for i in range(191)] + [420, 600, 900, 2500, 9000, 60000]
    w = len(xs)
    me = bpy.data.meshes.new('Water')
    me.from_pydata([(x * K, y * K, SEA * K) for y in ys for x in xs], [], [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(ys) - 1) for i in range(w - 1)])
    a = me.attributes.new('depth', 'FLOAT', 'POINT')
    k = 0
    for y in ys:
        for x in xs:
            a.data[k].value = min(1, max(0, (SEA - ground(x, y)) / 5)) if -900 < x < 300 and -900 < y < 460 else 1
            k += 1
    b_ = me.attributes.new('surf', 'FLOAT', 'POINT')
    k = 0
    for y in ys:
        for x in xs:
            b_.data[k].value = ramp(55, 78, x) + ramp(62, 88, y)
            k += 1
    c = me.attributes.new('swell', 'FLOAT', 'POINT')
    k = 0
    for y in ys:
        for x in xs:
            c.data[k].value = min(1, ramp(20, 130, x) + ramp(20, 190, y))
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
    calm = N('ShaderNodeMapRange')                                  # the swell stays out of the river
    open_sea = N('ShaderNodeAttribute')
    open_sea.attribute_name = 'swell'
    L(open_sea.outputs['Fac'], calm.inputs['Value'])
    calm.inputs['To Min'].default_value, calm.inputs['To Max'].default_value = .03, .4
    L(calm.outputs[0], bump2.inputs['Strength'])
    bump2.inputs['Distance'].default_value = .06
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
    land(); rocks(); water(); earth()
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
    for name in ('Lettering title', 'Lettering dates') if PLAIN else ():
        bpy.data.objects[name].hide_render = True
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
