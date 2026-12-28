"""How far is the model from the photos? Local image offsets in the solved views (owner: Claude).

  blender -b model/castle.blend --python-exit-code 1 -P model/survey/residual.py -- PHOTO_DIR OUTDIR [views]
PHOTO_DIR holds 1200 px copies named by the last nine digits of each photo.
The render is warped with the solved lens distortion, then matched to the photo patch by patch.
Along a straight edge only the offset across the edge is counted, since sliding along it cannot be seen.
"""
import json, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index('--') + 1:]
PHOTOS, OUT = args[:2]
VIEWS = dict(R=163408316, B=163425388, L=163437662, F=163454132, BL=163320833, FL=163338295, FR=163355556, C1=163622155, C2=163601473, C3=163636244, F2=164640614)
CAM = json.load(open(os.path.join(HERE, 'cameras.json')))
W, H, HALF, REACH = 1200, 904, 32, 16
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
pr = bpy.context.preferences.addons['cycles'].preferences
pr.compute_device_type = 'OPTIX'
pr.get_devices()
for d in pr.devices:
    d.use = d.type == 'OPTIX'
sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = 'GPU', 48, True
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.view_settings.view_transform = 'Standard'
sc.world = bpy.data.worlds.new('flat')
sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.62, .42, .26, 1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value = 1
sun = bpy.data.objects.new('sky', bpy.data.lights.new('sky', 'SUN'))
sun.data.energy, sun.data.angle = 1.6, 2.5
sc.collection.objects.link(sun)


def grey(path):
    im = bpy.data.images.load(path)
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(im.size[1], im.size[0], 4)[::-1, :, :3] @ np.array([.3, .59, .11])
    bpy.data.images.remove(im)
    return a


def grad(a):
    a = (np.roll(a, 1, 0) + 2 * a + np.roll(a, -1, 0)) / 4
    a = (np.roll(a, 1, 1) + 2 * a + np.roll(a, -1, 1)) / 4
    return (np.roll(a, -1, 1) - np.roll(a, 1, 1)) / 2, (np.roll(a, -1, 0) - np.roll(a, 1, 0)) / 2


rows = []
dg = bpy.context.evaluated_depsgraph_get()
for v in args[2:] or VIEWS:
    c = CAM[v]
    R = Matrix(c['R'])
    M = Matrix((R[0], -R[1], -R[2])).transposed().to_4x4()
    M.translation = c['C']
    cam = bpy.data.objects.new(v, bpy.data.cameras.new(v))
    sc.collection.objects.link(cam)
    cam.matrix_world, cam.data.sensor_width, cam.data.lens, cam.data.clip_start = M, 36, c['f'] / W * 36, .05
    sc.camera = cam
    p = os.path.join(OUT, v + '.png')
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    m = grey(p)
    ph = grey(os.path.join(PHOTOS, f'{VIEWS[v]}.jpg'))[:H]
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    a, b = (xx - 600) / c['f'], (yy - 451.75) / c['f']
    p, q = a.copy(), b.copy()
    for _ in range(6):
        k = 1 + c['k'] * (p * p + q * q)
        p, q = a / k, b / k
    u, w = np.clip(p * c['f'] + 600, 0, W - 1.01), np.clip(q * c['f'] + 452, 0, H - 1.01)
    i, j = w.astype(int), u.astype(int)
    fy, fx = w - i, u - j
    m = (m[i, j] * (1 - fx) + m[i, j + 1] * fx) * (1 - fy) + (m[i + 1, j] * (1 - fx) + m[i + 1, j + 1] * fx) * fy
    gx, gy = grad(m)
    hx, hy = grad(ph)
    g, h = np.minimum(np.hypot(gx, gy), .12), np.minimum(np.hypot(hx, hy), .12)
    Rt = np.array(c['R']).T
    n0 = len(rows)
    for cy in range(HALF + REACH + 4, H - HALF - REACH - 4, 24):
        for cx in range(HALF + REACH + 4, W - HALF - REACH - 4, 24):
            t = g[cy - HALF:cy + HALF, cx - HALF:cx + HALF]
            if t.std() < .012:
                continue
            # attribute the patch to its strongest edge pixel
            e = np.unravel_index(np.argmax(t), t.shape)
            py, px = cy - HALF + e[0], cx - HALF + e[1]
            names = set()
            loc = None
            for oy, ox in ((0, 0), (0, 3), (0, -3), (3, 0), (-3, 0)):
                d = Vector(Rt @ np.array([p[py + oy, px + ox], q[py + oy, px + ox], 1])).normalized()
                hit, l0, _, _, ob, _ = sc.ray_cast(dg, Vector(c['C']), d)
                if hit:
                    names.add(ob.name)
                    if loc is None or (l0 - Vector(c['C'])).length < (loc - Vector(c['C'])).length:
                        loc = l0
            if loc is None or any('paving' in x for x in names):
                continue
            t0 = t - t.mean()
            S = h[cy - HALF - REACH:cy + HALF + REACH, cx - HALF - REACH:cx + HALF + REACH]
            win = np.lib.stride_tricks.sliding_window_view(S, (2 * HALF, 2 * HALF))
            mu = win.mean((2, 3))
            cc = np.einsum('abij,ij->ab', win, t0)
            sd = np.sqrt(np.maximum(np.einsum('abij,abij->ab', win, win) / t.size - mu ** 2, 1e-9))
            z = cc / (t.size * sd * t.std())
            best = np.unravel_index(np.argmax(z), z.shape)
            dv = np.array([best[1] - REACH, best[0] - REACH], float)
            if z[best] < .5 or max(abs(dv)) >= REACH:
                rows.append((v, cx, cy, None, None, float(z[best]), sorted(names), [round(x, 2) for x in loc], 0))
                continue
            wx, wy = gx[cy - HALF:cy + HALF, cx - HALF:cx + HALF], gy[cy - HALF:cy + HALF, cx - HALF:cx + HALF]
            T = np.array([[(wx * wx).sum(), (wx * wy).sum()], [(wx * wy).sum(), (wy * wy).sum()]])
            ev, E = np.linalg.eigh(T)
            nrm = None
            if ev[0] < .12 * ev[1]:
                nrm = [float(E[0, 1]), float(E[1, 1])]
                dv = E[:, 1] * (dv @ E[:, 1])
            depth = (loc - Vector(c['C'])).length
            rows.append((v, cx, cy, float(dv[0]), float(dv[1]), float(z[best]), sorted(names), [round(x, 2) for x in loc], float(np.hypot(*dv) * depth / c['f']), nrm))
    good = [r for r in rows[n0:] if r[3] is not None]
    e = np.array([np.hypot(r[3], r[4]) for r in good])
    print(f'{v:3s} patches {len(good):4d} unmatched {len(rows) - n0 - len(good):3d}  px median {np.median(e):.1f}  p90 {np.percentile(e, 90):.1f}   units median {np.median([r[8] for r in good]):.3f} p90 {np.percentile([r[8] for r in good], 90):.3f}  mean shift ({np.mean([r[3] for r in good]):+.1f},{np.mean([r[4] for r in good]):+.1f})', flush=True)
    # overlay: photo in grey, model edges in red
    ov = np.stack([np.clip(ph * .8 + g * 6, 0, 1), ph * .8, ph * .8, np.ones_like(ph)], -1)[::-1].astype(np.float32)
    im = bpy.data.images.new('o', W, H)
    im.pixels.foreach_set(ov.ravel())
    im.filepath_raw, im.file_format = os.path.join(OUT, v + '-overlay.jpg'), 'JPEG'
    im.save()
json.dump(rows, open(os.path.join(OUT, 'residual.json'), 'w'))
good = [r for r in rows if r[3] is not None]
u = np.array([r[8] for r in good])
print(f'ALL {len(good)} patches, units: median {np.median(u):.3f} p90 {np.percentile(u, 90):.3f} p97 {np.percentile(u, 97):.3f}; unmatched {len(rows) - len(good)}')
by = {}
for r in good:
    for n in r[6]:
        by.setdefault(n.split('.')[0], []).append(r)
for n, rs in sorted(by.items(), key=lambda t: -np.median([r[8] for r in t[1]])):
    if len(rs) >= 3 and np.median([r[8] for r in rs]) > .03:
        vs = {}
        for r in rs:
            vs.setdefault(r[0], []).append((r[3], r[4]))
        print(f'{n:28s} n={len(rs):3d} median {np.median([r[8] for r in rs]):.3f} ', ' '.join(f'{k}({np.median([a for a, _ in x]):+.0f},{np.median([b for _, b in x]):+.0f})x{len(x)}' for k, x in vs.items()))
