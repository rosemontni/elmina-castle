"""One continuous shot: from above the river, over the bridges and the Great Court, into the room beneath the soldiers' quarters (owner: Claude).
  blender -b elmina/elmina.blend --python-exit-code 1 -P elmina/film.py -- OUTDIR [--draft] [--check] [--from F] [--to F] [--step N] [--size W]
The people are the ones the simulation places, at the middle room size with 400 held: web/room.json for this room (made by holding_room.mjs), simulation/simulation-site.json for the women's room.
"""
import json
import os
import sys
from math import cos, hypot, pi, radians, sin

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import bpy
from mathutils import Matrix, Vector

import film_staff
import render as day
from hinges import set_lift, set_open
from plan import ROOMS

K, sc = 1 / 7, bpy.context.scene
FPS = 24
HELD = '400'                                                       # people in the two rooms together
GATE = (32.6, 22.4)                                                # under stair 32 of the 1774 key
STOP = (32.75, 24.35)
opt = lambda name, d: int(args[args.index(name) + 1]) if name in args else d
args = sys.argv[sys.argv.index('--') + 1:]

# seconds, eye, point looked at (metres)
KEYS = [
    (0, (-72, -92, 88), (0, 2, 0)),
    (5, (-50, -88, 62), (2, 0, 0)),
    (10, (-14, -68, 24), (4, -8, 2)),
    (13.5, (.6, -46, 4.6), (4.2, -20, 2.6)),
    (16, (2.6, -36.5, 1.25), (4.6, -20, 2.2)),
    (19, (3.5, -29, 1.3), (4.7, -19, 1.9)),
    (22.5, (4.6, -20.6, 1.45), (6.7, -8, 1.9)),
    (26, (6.3, -11.4, 1.55), (7.0, -4, 1.7)),
    (28.5, (6.95, -6.2, 1.62), (9.0, 0, 1.8)),
    (30.5, (9.2, -1.5, 1.62), (12.5, 9, 2.6)),
    (32.5, (10.2, 2.6, 1.62), (24, 14, 4.2)),
    (36, (15.5, 8.2, 1.62), (33, 18.5, 4.4)),
    (40, (23.5, 14.2, 1.62), (33.5, 21.5, 3.4)),
    (43.5, (30.2, 17.2, 1.62), (33.0, 23, 1.7)),
    (46, (32.5, 19.6, 1.62), (32.65, 26, 1.5)),
    (48.6, (32.65, 22.4, 1.6), (32.8, 27, 1.5)),
    (50.6, (32.72, 23.7, 1.6), (34.2, 27, 1.5)),
    (52.6, (*STOP, 1.6), (37.5, 25.6, 1.5)),
    (55.4, (*STOP, 1.6), (36.2, 22.2, 1.5)),
    (57.6, (*STOP, 1.6), (32.75, 20.4, 1.45)),
    (64.2, (*STOP, 1.6), (32.68, 20.4, 1.45)),
    (67.2, (*STOP, 1.6), (35.8, 22.0, 1.5)),
    (70, (*STOP, 1.6), (37.6, 25.2, 1.55)),
    (76, (*STOP, 1.6), (37.6, 25.5, 1.55)),
]
SHUT = (58.6, 62.2)                                                # the gate closes
DARK = 76.0                                                        # cut to black


def hermite(t, pick):
    ks = KEYS
    i = max(0, min(len(ks) - 2, next((j for j in range(len(ks) - 1) if t < ks[j + 1][0]), len(ks) - 2)))

    def slope(j):
        a, b = max(0, j - 1), min(len(ks) - 1, j + 1)
        if a == b or j in (0, len(ks) - 1):
            return Vector()
        d0, d1 = ks[j][0] - ks[a][0], ks[b][0] - ks[j][0]
        s0, s1 = (pick(ks[j]) - pick(ks[a])) / d0, (pick(ks[b]) - pick(ks[j])) / d1
        return Vector([0 if u * v <= 0 else 2 * u * v / (u + v) for u, v in zip(s0, s1)])         # never overshoots
    h = ks[i + 1][0] - ks[i][0]
    s = min(1, max(0, (t - ks[i][0]) / h))
    p, q, m, n = pick(ks[i]), pick(ks[i + 1]), slope(i) * h, slope(i + 1) * h
    return p * (2 * s**3 - 3 * s**2 + 1) + m * (s**3 - 2 * s**2 + s) + q * (3 * s**2 - 2 * s**3) + n * (s**3 - s**2)


eye = lambda t: hermite(t, lambda k: Vector(k[1]))
look = lambda t: hermite(t, lambda k: Vector(k[2]))


def bob(t):
    """A slight walking movement, only where the way is on foot; the sound uses the same steps."""
    on = day.ramp(16, 18.5, t) * (1 - day.ramp(50.5, 52.4, t))
    return on * .012 * sin(2 * pi * 1.75 * t)


def exposure(t):
    out, dim = -2.2, 2.9
    e = out + (dim - out) * day.ramp(45.4, 51.5, t)
    passage = .9 * day.ramp(26.8, 28.3, t) * (1 - day.ramp(29.8, 31.2, t))
    return e + passage + 1.5 * day.ramp(SHUT[1] - .6, 70, t)      # the eye grows used to the dark


def crowd(who='men', key='31'):
    """Everyone the simulation puts in this room at this number, sitting or lying where it places them."""
    data = json.load(open(os.path.join(HERE, '..', *(('web', 'room.json') if who == 'men' else ('simulation', 'simulation-site.json')))))
    here = data['people'][HELD] if who == 'men' else data['spread']['middle'][HELD]['people'][who]
    x0, x1, y0, y1 = ROOMS[key]
    if x1 - x0 < y1 - y0:                                          # the simulation lays every room lengthwise
        here = [(p[1], y1 - y0 - p[0], p[2] - 90, *p[3:]) for p in here]
    fine = os.path.join(HERE, '..', 'renders', 'people-film.glb')  # smoother figures: people.py with 20000 triangles each
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=fine if os.path.exists(fine) else os.path.join(HERE, '..', 'web', 'people.glb'))
    new = set(bpy.data.objects) - before
    m = bpy.data.materials.get('People') or bpy.data.materials.new('People')
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value, b.inputs['Roughness'].default_value = (.17, .155, .14, 1), .95
    shapes = {}
    for o in new:
        if o.type == 'MESH':
            me = shapes[o.name.split('.')[0]] = o.data.copy()
            me.transform(o.matrix_world)
            me.materials.clear()
            me.materials.append(m)
            me.shade_smooth()
    for o in new:
        bpy.data.objects.remove(o)
    for x, y, deg, w, d, h, pose in here:
        o = bpy.data.objects.new('Person', shapes[pose])
        o.matrix_world = Matrix.Translation(Vector((x0 + x, y0 + y, .02)) * K) @ Matrix.Rotation(radians(deg), 4, 'Z') @ Matrix.Diagonal((w * K, d * K, h * K, 1))
        sc.collection.objects.link(o)
    print(who, len(here), 'people', flush=True)
    return len(here)


def lens(stops, base={}):
    """Open the lens in the light itself, not in the picture: in a dark room the denoiser leaves specks when all values are tiny."""
    if not base:
        base.update({l: l.energy for l in bpy.data.lights})
        base.update({n: n.inputs['Strength'].default_value for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND'})
    for k, v in base.items():
        if hasattr(k, 'energy'):
            k.energy = v * 2 ** stops
        else:
            k.inputs['Strength'].default_value = v * 2 ** stops
    sc.view_settings.exposure = 0
    sc.cycles.sample_clamp_indirect = 4 * 2 ** max(0, stops)


at_gate = lambda o: hypot(o.matrix_world.translation.x / K - GATE[0], o.matrix_world.translation.y / K - GATE[1]) < 1.6 and o.matrix_world.translation.z / K < 2.5

if __name__ == '__main__':
    out = args[0]
    os.makedirs(out, exist_ok=True)
    day.DRAFT = True
    cam = day.setup()
    day.sky(41, 128)
    crowd()
    set_lift(0)
    set_open(.95)
    staff = film_staff.add_staff()
    plain = bpy.data.materials['People']                           # everyone in the film is a plain figure without a face or colours
    for o in bpy.data.objects:
        for k, m in enumerate(o.data.materials if o.type == 'MESH' else ()):
            if m and m.name.startswith('Staff'):
                o.data.materials[k] = plain
    leaves = [o for o in bpy.data.objects if 'hinge' in o and at_gate(o)]
    print('gate leaves', [(o.name, [round(v / K, 2) for v in o.matrix_world.translation], round(o['open_max']), o['open_sign']) for o in leaves], flush=True)
    names = {o.name for o in leaves}
    r = sc.render
    w = opt('--size', 640)
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, round(w * 9 / 16), 100
    r.use_persistent_data = True
    sc.cycles.samples, sc.cycles.adaptive_threshold = (24, .1) if '--draft' in args else (256, .02)
    sc.cycles.sample_clamp_indirect = 4
    sc.cycles.denoiser, sc.cycles.denoising_prefilter, sc.cycles.denoising_quality = 'OPENIMAGEDENOISE', 'ACCURATE', 'HIGH'      # the other one leaves dark specks
    sc.cycles.max_bounces, sc.cycles.diffuse_bounces = 12, 10
    cam.data.sensor_width = 36
    if '--check' in args:                                          # distance from the lens to the nearest surface along the whole way
        dg = bpy.context.evaluated_depsgraph_get()
        for i in range(int(12 * 4), int(53 * 4)):
            t = i / 4
            p, worst = eye(t), (9, None)
            for a in range(16):
                for dz in (-.35, 0, .35):
                    d = Vector((cos(a * pi / 8), sin(a * pi / 8), dz)).normalized()
                    hit, loc, _, _, o, _ = sc.ray_cast(dg, p * K, d, distance=.6 * K)
                    if hit:
                        worst = min(worst, ((loc / K - p).length, o.name))
            floor = sc.ray_cast(dg, p * K, Vector((0, 0, -1)), distance=60 * K)
            up = (p.z - floor[1].z / K) if floor[0] else None
            if worst[1] and worst[0] < .4 or up is None or t > 16 and not 1.35 < up < 1.95:
                print('t %.2f' % t, [round(v, 2) for v in p], 'nearest %.2f %s' % (worst[0], worst[1]), 'above floor', up and round(up, 2), floor[4].name if floor[0] else None)
        raise SystemExit
    if '--room' in args:                                           # one still at eye level along the larger room, for the page
        cam.location, cam.data.lens = Vector((*STOP, 1.62)) * K, 21
        cam.rotation_euler = (Vector((20, 25.15, .75)) - Vector((*STOP, 1.62))).to_track_quat('-Z', 'Y').to_euler()
        lens(opt('--light', 25) / 10)
        r.resolution_y = round(w * 9 / 20)
        r.filepath = os.path.join(out, 'room.png')
        r.image_settings.file_format = 'PNG'
        bpy.ops.render.render(write_still=True)
        raise SystemExit
    step = opt('--step', 1)
    for f in range(opt('--from', 0), opt('--to', int(DARK * FPS)), step):
        path = os.path.join(out, 'f%04d.jpg' % f)
        if os.path.exists(path):
            continue
        t = f / FPS
        p = eye(t) + Vector((0, 0, bob(t)))
        film_staff.pose_staff(staff, t)
        cam.location = p * K
        cam.rotation_euler = (look(t) - eye(t)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = 34 - 11 * day.ramp(8, 16, t)
        share = .95 * (1 - day.ramp(*SHUT, t) ** 1.0)
        set_open(share, lambda o: o.name in names)
        lens(exposure(t))
        r.filepath = path
        bpy.ops.render.render(write_still=True)
