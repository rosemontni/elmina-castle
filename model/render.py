"""Final images and film (owner: Claude). Needs castle.blend from build.py.

  blender -b --factory-startup -P model/render.py -- stills [name ...] [--draft]
  blender -b --factory-startup -P model/render.py -- film [--draft]
  blender -b --factory-startup -P model/render.py -- match FR OUT.png [--draft]   the solved camera of a photograph
"""
import os, sys
from math import cos, pi, radians, sin
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import bpy
from mathutils import Vector
import environment

args = sys.argv[sys.argv.index('--') + 1:]
DRAFT = '--draft' in args
args = [a for a in args if a != '--draft']
OUT = os.path.join(os.path.dirname(HERE), 'renders', 'draft' if DRAFT else '')
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
with bpy.data.libraries.load(os.path.join(HERE, 'castle.blend')) as (src, dst):
    dst.collections = ['Castle']
sc.collection.children.link(dst.collections[0])
ROOM = environment.build_gallery()
bpy.data.objects['Moat floor'].data.materials[0] = environment.material('pits', (.004, .004, .004), .45)[0]  # painted black in the photos

sc.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences
pr.compute_device_type = 'OPTIX'
pr.get_devices()
for d in pr.devices:
    d.use = d.type == 'OPTIX'
sc.cycles.device = 'GPU'
sc.cycles.use_denoising = True
sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.use_adaptive_sampling = True
sc.cycles.max_bounces = 8
sc.cycles.sample_clamp_indirect = 6
sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'AgX'
sc.world = bpy.data.worlds.new('World')
sc.world.use_nodes = True
BG = sc.world.node_tree.nodes['Background'].inputs


def light(kind, loc, target, power, size, color, angle=None):
    d = bpy.data.lights.new('Light', kind)
    d.energy, d.color = power, color
    if kind == 'AREA':
        d.shape, d.size = 'DISK', size
    else:
        d.shadow_soft_size, d.spot_size, d.spot_blend = size, radians(angle), .6
    o = bpy.data.objects.new('Light', d)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(o)
    return o


WARM, DAY = (1, .88, .74), (.80, .89, 1)

ramp = next(n for n in bpy.data.materials['Gallery oak'].node_tree.nodes if n.type == 'VALTORGB').color_ramp.elements
ramp[0].color, ramp[1].color = (.27, .115, .040, 1), (.66, .37, .165, 1)  # closer to the photographed floor


def gallery_day():
    """Museum light as in the photos: warm ceiling spots, daylight through the curtain."""
    BG[0].default_value, BG[1].default_value = (1, .90, .78, 1), .30
    return [light('SPOT', (-6, -6, 13), (0, 3, .5), 6500, .35, WARM, 62), light('SPOT', (5, 11, 13), (0, 3.5, .5), 5200, .35, WARM, 62),
            light('SPOT', (-9, 9, 13), (-2, 3, .5), 2600, .4, WARM, 60), light('AREA', (17.5, 3, 6), (0, 3, 1), 6500, 11, DAY),
            light('AREA', (0, 3, 15), (0, 3, 0), 900, 9, (1, .88, .74))]


def low_key():
    """The gallery after hours: one cool raking light, a faint warm answer, everything else falls away."""
    BG[0].default_value, BG[1].default_value = (.35, .5, 1, 1), .02
    return [light('SPOT', (12.5, -2.6, 5.6), (-.6, 2.4, .7), 9000, .14, (.78, .88, 1), 46), light('SPOT', (-10, 8, 9), (-1, 3, 1.5), 1500, .4, (1, .62, .34), 40)]


def opening_light():
    """The low light with a tighter edge, so the wall behind stays dark for the title."""
    BG[0].default_value, BG[1].default_value = (.35, .5, 1, 1), .02
    ls = [light('SPOT', (12.5, -2.6, 5.6), (.3, 2.4, .2), 10500, .14, (.78, .88, 1), 44), light('SPOT', (-10, 8, 9), (-1, 3, 1.5), 1500, .4, (1, .62, .34), 40)]
    ls[0].data.spot_blend = 1
    return ls


def entrance_light():
    """The low light again, moved forward so no bastion shadow crosses the title."""
    BG[0].default_value, BG[1].default_value = (.35, .5, 1, 1), .02
    return [light('SPOT', (9.6, -4.9, 5.6), (.2, .5, .7), 6000, .12, (.86, .92, 1), 40), light('SPOT', (-10, 2, 8), (-1, 1, 1.5), 900, .4, (1, .62, .34), 40)]


def gate_light():
    """One pool of light on the Gate of No Return."""
    BG[0].default_value, BG[1].default_value = (.35, .5, 1, 1), .02
    return [light('SPOT', (5.5, 13.5, 6.0), (.1, 6.5, .62), 2600, .10, (1, .86, .70), 21), light('SPOT', (13, 9, 6.5), (0, 3, 1.2), 1500, .2, (.62, .78, 1), 50)]


def side_light():
    """Late sun through the window: long shadows across the courtyard."""
    BG[0].default_value, BG[1].default_value = (.62, .76, 1, 1), .16
    return [light('SPOT', (11.5, 6.6, 9.0), (0, 3, .3), 15000, .16, (1, .72, .45), 52), light('AREA', (-9, -3, 9), (0, 3, 1), 420, 7, DAY)]


def portrait_light():
    """Gallery light for a portrait: a warm key from the side for relief, cool daylight in the shadows, a dim wall behind."""
    BG[0].default_value, BG[1].default_value = (.80, .88, 1, 1), .10
    return [light('SPOT', (11, -3.5, 9.5), (-.2, 2.8, .5), 11500, .22, (1, .87, .72), 50), light('SPOT', (-9, 9, 11), (-.5, 3.2, .8), 3000, .4, WARM, 50), light('AREA', (-10, -7, 8), (0, 2.5, 1), 520, 7, DAY)]


def portrait_left():
    BG[0].default_value, BG[1].default_value = (.80, .88, 1, 1), .10
    return [light('SPOT', (-11, -3.5, 9.5), (.2, 2.8, .5), 11500, .22, (1, .87, .72), 50), light('SPOT', (9, 9, 11), (.5, 3.2, .8), 3000, .4, WARM, 50), light('AREA', (10, -7, 8), (0, 2.5, 1), 520, 7, DAY)]


SHOTS = {  # name: (light, camera, target, lens, f-stop, exposure)
    '1-gallery': (gallery_day, (7.6, -9.4, 6.6), (.1, 2.55, .45), 37, 8, .75),
    '2-low-key': (low_key, (8.0, -8.9, 4.4), (.0, 2.6, .75), 38, 5.6, .45),
    '3-courtyard': (side_light, (5.7, 3.9, 4.75), (-.5, 3.38, .62), 27, 5.6, .35),
    '4-gate-of-no-return': (gate_light, (1.5, 12.6, 1.8), (-.05, 6.0, .72), 40, 4, .6),
    '5-entrance': (entrance_light, (1.6, -5.3, 2.2), (.35, .6, .98), 38, 4, .35),
    '6-rear-and-warehouse': (gallery_day, (-8.8, 11.9, 6.6), (-.5, 3.1, .5), 37, 8, .75),
    'a-portrait': (portrait_light, (7.4, -9.6, 5.6), (.05, 2.75, .55), 37, 11, .5),
    'b-portrait-high': (portrait_light, (5.6, -8.4, 9.2), (.12, 3.05, .30), 35, 11, .5),
    'c-portrait-left': (portrait_left, (-7.6, -9.4, 5.6), (-.05, 2.75, .55), 37, 11, .5),
    '7-from-above': (side_light, (.05, 3.249, 17.0), (.05, 3.25, 0), 46, 11, .6),
}


OPENING = {  # wide and tall frames for the top of the site: size, camera shift that leaves dark room for the title
    '8-opening-wide': ((3200, 1300), (-.19, .0)), '9-opening-tall': ((1500, 1500), (.0, .0))}
SHOTS['8-opening-wide'] = (opening_light, (8.0, -8.9, 4.4), (.0, 2.6, .75), 22.5, 8, .45)
SHOTS['9-opening-tall'] = (opening_light, (8.0, -8.9, 4.4), (.0, 2.6, .75), 35, 8, .45)


def camera(name, loc, target, lens, stop):
    d = bpy.data.cameras.new(name)
    d.lens, d.clip_start = lens, .05
    d.dof.use_dof = True
    d.dof.aperture_fstop = stop / 4  # one unit is about 25 cm, so the blur is scaled to match
    d.dof.focus_distance = (Vector(target) - Vector(loc)).length * .93
    o = bpy.data.objects.new(name, d)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(o)
    return o


def posts(show):
    for k in ('Steel posts', 'White rope'):
        ROOM[k].hide_render = not show


def stills(names):
    sc.cycles.samples = 64 if DRAFT else 512
    sc.cycles.adaptive_threshold = .05 if DRAFT else .012
    sc.render.image_settings.file_format = 'JPEG' if DRAFT else 'PNG'
    for name, (lit, loc, target, lens, stop, exposure) in SHOTS.items():
        if names and not any(name.startswith(n) for n in names):
            continue
        ls = lit()
        sc.view_settings.exposure = exposure
        sc.view_settings.look = 'AgX - Medium High Contrast'
        posts(name[0] in '16')
        sc.camera = camera(name, loc, target, lens, stop)
        (w, h), (sc.camera.data.shift_x, sc.camera.data.shift_y) = OPENING.get(name, ((3200, 2000), (0, 0)))
        sc.render.resolution_x, sc.render.resolution_y = (w * 3 // 8, h * 3 // 8) if DRAFT else (w, h)
        sc.render.filepath = os.path.join(OUT, name + ('.jpg' if DRAFT else '.png'))
        bpy.ops.render.render(write_still=True)
        for o in ls:
            bpy.data.objects.remove(o)


FPS, LENGTH = 24, 26
PATH = [  # seconds, angle round (0, 3.2) in degrees with -90 in front, distance, height, target
    (0, -56, 14.2, 6.4, (.1, 2.9, .85)), (7, -84, 8.3, 2.5, (.35, .55, 1.0)), (9, -82, 8.3, 2.7, (.35, .7, 1.0)),
    (13.5, -34, 9.0, 6.4, (.1, 2.9, .6)), (17, 5, 6.7, 5.3, (-.5, 3.4, .95)), (19, 22, 7.1, 5.4, (-.4, 3.5, .9)),
    (22.5, 68, 10.2, 4.0, (-.05, 5.2, .7)), (25, 88, 9.4, 2.0, (-.05, 5.9, .72)), (26, 88.5, 9.3, 1.95, (-.05, 5.9, .72))]
CUES = [  # light, then (second, share of full power)
    (low_key, (0, 1), (4, 1), (7, 0)), (entrance_light, (0, 0), (4, 0), (7, 1), (9.5, 1), (13, 0)),
    (side_light, (0, 0), (9.5, 0), (13, 1), (19, 1), (22.5, 0)), (gate_light, (0, 0), (19, 0), (22.5, 1), (26, 1))]


def smooth(keys, t):
    """Monotone cubic through (time, value) keys: no overshoot, and it comes to rest at both ends."""
    n = len(keys)
    d = [(keys[i + 1][1] - keys[i][1]) / (keys[i + 1][0] - keys[i][0]) for i in range(n - 1)]
    m = [0] + [2 * a * b / (a + b) if a * b > 0 else 0 for a, b in zip(d, d[1:])] + [0]
    for i in range(n - 1):
        (t0, a), (t1, b) = keys[i], keys[i + 1]
        if t <= t1:
            h = t1 - t0
            u = max(0, (t - t0) / h)
            return (2*u**3 - 3*u*u + 1) * a + (u**3 - 2*u*u + u) * h * m[i] + (3*u*u - 2*u**3) * b + (u**3 - u*u) * h * m[i + 1]
    return keys[-1][1]


def film():
    """One slow move: the whole castle, the entrance, over the court, and round to the Gate of No Return."""
    N = FPS * LENGTH
    rigs, worlds = [], []
    for make, *cue in CUES:
        rigs.append([(o.data, o.data.energy, cue) for o in make()])
        worlds.append((tuple(BG[0].default_value), BG[1].default_value, cue))
    posts(False)
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.view_settings.exposure = .45
    sc.render.fps, sc.frame_start, sc.frame_end = FPS, 1, N
    sc.render.resolution_x, sc.render.resolution_y = (640, 360) if DRAFT else (1920, 1080)
    sc.cycles.samples = 24 if DRAFT else 128
    sc.cycles.adaptive_threshold = .06 if DRAFT else .025
    cam = sc.camera = camera('Move', (0, -11, 5), (0, 3.2, .6), 36, 8)
    cam.rotation_mode = 'QUATERNION'
    last = None
    for f in range(1, N + 1):
        t = (f - 1) / FPS
        a, r, z, x1, y1, z1 = (smooth([(k[0], v(k)) for k in PATH], t) for v in (
            lambda k: radians(k[1]), lambda k: k[2], lambda k: k[3], lambda k: k[4][0], lambda k: k[4][1], lambda k: k[4][2]))
        loc, aim = Vector((r * cos(a), 3.2 + r * sin(a), z)), Vector((x1, y1, z1))
        q = (aim - loc).to_track_quat('-Z', 'Y')
        if last and last.dot(q) < 0:
            q.negate()
        last = q
        cam.location, cam.rotation_quaternion = loc, q
        cam.data.dof.focus_distance = (aim - loc).length * .95
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_quaternion', frame=f)
        cam.data.dof.keyframe_insert('focus_distance', frame=f)
        for rig in rigs:
            for d, power, cue in rig:
                d.energy = power * smooth(cue, t)
                d.keyframe_insert('energy', frame=f)
        share = [s * smooth(cue, t) for _, s, cue in worlds]
        total = sum(share) or 1
        BG[0].default_value = [sum(w[0][i] * s for w, s in zip(worlds, share)) / total for i in range(4)]
        BG[1].default_value = sum(share)
        BG[0].keyframe_insert('default_value', frame=f)
        BG[1].keyframe_insert('default_value', frame=f)
    if DRAFT:
        sc.frame_step = 24
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 97
    sc.render.filepath = os.path.join(args[1], 'f')
    bpy.ops.render.render(animation=True)


def photo_light():
    """The gallery as it was when the photographs were taken: soft ceiling light, daylight through the curtain."""
    SOFT = (1, .95, .90)
    BG[0].default_value, BG[1].default_value = (.97, .97, 1, 1), .50
    return [light('AREA', (17.5, 5, 7), (0, 3, 1), 3400, 11, DAY), light('AREA', (0, 3, 15), (0, 3, 0), 1900, 12, (1, .98, .97)),
            light('SPOT', (8, 10, 13), (3.5, 3, .5), 2600, .5, SOFT, 60), light('SPOT', (-8, 8, 13), (-1, 3, .5), 2200, .6, SOFT, 62),
            light('SPOT', (10, -4, 12), (4.0, 2.6, 1.7), 5200, .5, (1, .95, .88), 24),
            light('AREA', (-6, 6, 14), (-10, 21, 4), 4200, 5, SOFT), light('AREA', (0, 6, 14), (-19, 8, 4), 4200, 5, SOFT)]


def match(view, out):
    """The model through the camera of one photograph: its place, direction, focal length and lens curve, under the gallery's lamps."""
    import json
    import numpy as np
    from mathutils import Matrix
    c = json.load(open(os.path.join(HERE, 'survey', 'cameras.json')))[view]
    import museum
    museum.build()
    museum.lights()
    for n in ('Gallery walls', 'Oak joints', 'Oak strips', 'Pleated curtain'):
        ROOM[n].hide_render = True
    curtain = light('AREA', (13.5, 4, 6), (0, 4, 1), 120, 11, (.72, .88, 1.15))
    curtain.visible_camera = False
    BG[0].default_value, BG[1].default_value = (.93, 1, 1.07, 1), .165
    sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = 'Standard', 'None', .13
    sc.view_settings.use_curve_mapping = True  # the phone's contrast
    curve = sc.view_settings.curve_mapping.curves[3].points
    for x, y in ((.015, .004), (.08, .078), (.20, .205), (.45, .485), (.75, .81)):
        curve.new(x, y)
    sc.view_settings.curve_mapping.update()
    W, H = (1200, 904) if DRAFT else (2800, 2108)
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.cycles.samples, sc.cycles.adaptive_threshold = (64, .05) if DRAFT else (512, .012)
    sc.render.image_settings.file_format = 'PNG'
    d = bpy.data.cameras.new(view)
    d.sensor_width, d.lens, d.clip_start, d.clip_end = 36, c['f'] / 1200 * 36, .05, 500
    cam = sc.camera = bpy.data.objects.new(view, d)
    R = Matrix(c['R'])
    M = Matrix((R[0], -R[1], -R[2])).transposed().to_4x4()
    M.translation = c['C']
    cam.matrix_world = M
    sc.collection.objects.link(cam)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(out)
    im.colorspace_settings.name = 'Non-Color'
    a = np.empty(W * H * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(H, W, 4)[::-1]
    f = c['f'] * W / 1200
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x, y = (xx - W / 2) / f, (yy - H / 2) / f
    p, q = x.copy(), y.copy()
    for _ in range(6):  # the survey's lens: seen = straight * (1 + k r2)
        k = 1 + c['k'] * (p * p + q * q)
        p, q = x / k, y / k
    u, v = np.clip(p * f + W / 2, 0, W - 1.01), np.clip(q * f + H / 2, 0, H - 1.01)
    i, j = v.astype(int), u.astype(int)
    fy, fx = (v - i)[..., None], (u - j)[..., None]
    a = (a[i, j] * (1 - fx) + a[i, j + 1] * fx) * (1 - fy) + (a[i + 1, j] * (1 - fx) + a[i + 1, j + 1] * fx) * fy
    im.pixels.foreach_set(a[::-1].astype(np.float32).ravel())
    im.filepath_raw, im.file_format = out, 'PNG'
    im.save()


if args[0] == 'film':
    film()
elif args[0] == 'match':
    match(*args[1:3])
else:
    stills(args[1:])
