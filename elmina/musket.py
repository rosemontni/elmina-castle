"""Dutch flintlock musket with bayonet for the guards of the film (owner: Claude). Metres, muzzle towards +x, lock on the -y side.
Total length 61 1/4 in, barrel 44 in, calibre .81: "Dutch" musket about 1730-1740, https://emuseum.history.org/objects/21559/dutch-musket
Flat bayonet after Colonial Williamsburg 2004-6, Low Countries c.1740-60,
https://emuseum.colonialwilliamsburg.org/objects/70011/dutch-flatbladed-bayonet
Separate comparators. Fit, blade thickness, taper, wear and issue at Elmina are inferred.
  blender -b --factory-startup --python-exit-code 1 -P elmina/musket.py -- OUT.png     renders a test picture"""
import math
import sys

import bpy
from mathutils import Vector

INCH = .0254
LENGTH, BARREL, BORE = 61.25 * INCH, 44 * INCH, .81 * INCH
BREECH = LENGTH - BARREL


def material(name, dark, light, metal, rough, scale, bump, stretch=(1, 1, 1)):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    n, l = t.nodes, t.links
    p = next(x for x in n if x.type == 'BSDF_PRINCIPLED')
    p.inputs['Metallic'].default_value = metal
    c, s = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeMapping')
    s.inputs['Scale'].default_value = stretch
    l.new(c.outputs['Object'], s.inputs['Vector'])
    big, fine = n.new('ShaderNodeTexNoise'), n.new('ShaderNodeTexNoise')
    for x, k, d in ((big, scale, 5), (fine, scale * 9, 3)):
        x.inputs['Scale'].default_value, x.inputs['Detail'].default_value = k, d
        l.new(s.outputs['Vector'], x.inputs['Vector'])
    r = n.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .34, .60
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*dark, 1), (*light, 1)
    l.new(big.outputs['Fac'], r.inputs['Fac'])
    g = n.new('ShaderNodeNewGeometry')                              # bright, worn edges
    e = n.new('ShaderNodeMapRange')
    e.inputs['From Min'].default_value, e.inputs['From Max'].default_value, e.inputs['To Max'].default_value = .51, .60, .55
    l.new(g.outputs['Pointiness'], e.inputs['Value'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    l.new(e.outputs['Result'], mix.inputs[0])
    l.new(r.outputs['Color'], mix.inputs[6])
    mix.inputs[7].default_value = (*[min(1, 1.7 * v) for v in light], 1)
    l.new(mix.outputs[2], p.inputs['Base Color'])
    q = n.new('ShaderNodeMapRange')
    q.inputs['To Min'].default_value, q.inputs['To Max'].default_value = rough + .2, rough - .06
    l.new(big.outputs['Fac'], q.inputs['Value'])
    l.new(q.outputs['Result'], p.inputs['Roughness'])
    b = n.new('ShaderNodeBump')
    b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = bump, .0006
    l.new(fine.outputs['Fac'], b.inputs['Height'])
    l.new(b.outputs['Normal'], p.inputs['Normal'])
    return m


def loft(name, rows, mat, n=28, power=2.4, smooth=1):
    """Closed skin through sections (x, z, half height, half width)."""
    if len(rows) > 8:                                                 # a fair curve through the sections of the stock
        full = []
        for i in range(len(rows) - 1):
            a, b, c, d = rows[max(0, i - 1)], rows[i], rows[i + 1], rows[min(len(rows) - 1, i + 2)]
            for k in range(6):
                u, x = k / 6, b[0] + (c[0] - b[0]) * k / 6
                h = c[0] - b[0]
                m0 = [(q - p) / max(1e-6, c[0] - a[0]) * h for p, q in zip(a, c)]
                m1 = [(q - p) / max(1e-6, d[0] - b[0]) * h for p, q in zip(b, d)]
                full.append((x, *[(2 * u ** 3 - 3 * u * u + 1) * b[j] + (u ** 3 - 2 * u * u + u) * m0[j] + (3 * u * u - 2 * u ** 3) * c[j] + (u ** 3 - u * u) * m1[j] for j in (1, 2, 3)]))
        rows = full + [rows[-1]]
    v, f = [], []
    for x, z, h, w in rows:
        for k in range(n):
            a = math.tau * k / n
            c, s = math.cos(a), math.sin(a)
            v.append((x, math.copysign(abs(c) ** (2 / power), c) * w, z + math.copysign(abs(s) ** (2 / power), s) * h))
    for r in range(len(rows) - 1):
        f += [(r * n + k, r * n + (k + 1) % n, (r + 1) * n + (k + 1) % n, (r + 1) * n + k) for k in range(n)]
    f += [tuple(range(n))[::-1], tuple(range((len(rows) - 1) * n, len(rows) * n))]
    return mesh(name, v, f, mat, smooth)


def mesh(name, v, f, mat, smooth=0, bevel=0):
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    o.select_set(False)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL')
        b.width, b.segments, b.limit_method = bevel, 3, 'ANGLE'
    if smooth:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(40))
    return o


def tube(name, a, b, r0, r1, mat, n=32, y=0, z=0):
    return loft(name, [(a, z, r0, r0), (b, z, r1, r1)], mat, n, 2)


def plate(name, outline, y0, y1, mat, bevel=.001):
    """Flat piece in the x-z plane between two depths."""
    if len(outline) > 5:                                              # filed round, not cut with straight edges
        for _ in range(2):
            outline = [tuple(a + (b - a) * u for a, b in zip(p, q)) for p, q in zip(outline, outline[1:] + outline[:1]) for u in (.22, .78)]
    n = len(outline)
    v = [(x, y, z) for y in (y0, y1) for x, z in outline]
    return mesh(name, v, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], mat, 1, bevel)


def wire(name, points, r, mat, flat=1):
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.resolution_u = '3D', r, 4, 10
    s = c.splines.new('NURBS')
    s.points.add(len(points) - 1)
    for p, q in zip(s.points, points):
        p.co = (q[0], q[1] / flat, q[2], 1)
    s.use_endpoint_u, s.order_u = True, 3
    c.materials.append(mat)
    o = bpy.data.objects.new(name, c)
    o.scale.y = flat
    bpy.context.scene.collection.objects.link(o)
    return o


def musket(bayonet=True):
    wood = material('Musket walnut', (.030, .012, .005), (.115, .048, .018), 0, .46, 9, .5, (.7, 9, 9))
    steel = material('Musket steel', (.075, .052, .036), (.33, .315, .30), 1, .42, 34, .45)
    brass = material('Musket brass', (.22, .125, .035), (.50, .33, .11), 1, .34, 22, .2)
    flint = material('Flint', (.05, .045, .04), (.16, .14, .12), 0, .4, 60, .6)
    parts = []
    add = parts.append
    B = BREECH
    add(loft('Stock', [(.004, -.078, .061, .0245), (.05, -.073, .0595, .026), (.13, -.060, .053, .0258), (.21, -.046, .043, .0235), (.28, -.031, .0315, .0205), (.335, -.021, .0262, .0195),
                       (.385, -.016, .0268, .0215), (B, -.0145, .029, .0245), (B + .09, -.0145, .029, .0245), (B + .17, -.0135, .0265, .022), (B + .30, -.0125, .0225, .0195), (B + .62, -.011, .019, .0175),
                       (LENGTH - .115, -.009, .0155, .0152)], wood))
    add(loft('Barrel', [(B - .012, 0, .0125, .012), (B, 0, .0178, .0178), (B + .10, 0, .0172, .0172), (B + .45, 0, .0142, .0142), (LENGTH - .03, 0, .0124, .0124), (LENGTH, 0, .0124, .0124),
                        (LENGTH, 0, BORE / 2, BORE / 2), (LENGTH - .06, 0, BORE / 2, BORE / 2)], steel, 40, 2))
    add(tube('Ramrod', B + .16, LENGTH - .012, .0044, .0052, wood, 14, z=-.0245))
    for x in (B + .30, B + .55, B + .80):
        add(tube('Pipe', x, x + .035, .0085, .0085, brass, 24, z=-.0245))
    add(loft('Nose band', [(LENGTH - .135, -.0088, .0168, .0163), (LENGTH - .108, -.0088, .0162, .0158)], brass))
    add(loft('Butt plate', [(-.001, -.078, .0605, .024), (.0045, -.078, .0622, .0257)], brass))
    add(mesh('Butt tang', [(x, y, z) for x, z in ((.0, -.0165), (.075, -.0120)) for y in (-.009, .009)] + [(x, y, z - .004) for x, z in ((.0, -.0165), (.075, -.0120)) for y in (-.009, .009)],
             [(0, 1, 3, 2), (4, 6, 7, 5), (0, 2, 6, 4), (1, 5, 7, 3), (0, 4, 5, 1), (2, 3, 7, 6)], brass, 0, .001))
    y = -.0245                                                        # the lock
    add(plate('Lock plate', [(B - .108, -.018), (B - .085, -.008), (B - .045, -.001), (B + .02, .001), (B + .052, -.001), (B + .060, -.012), (B + .054, -.024), (B + .01, -.030), (B - .05, -.030), (B - .09, -.026)], y - .0045, y + .006, steel, .0016))
    add(plate('Cock', [(B - .040, -.022), (B - .028, -.024), (B - .018, -.014), (B - .019, .002), (B - .026, .016), (B - .024, .028), (B - .012, .034), (B - .004, .040), (B - .004, .045), (B - .034, .043), (B - .040, .030), (B - .038, .014), (B - .034, .002), (B - .042, -.010)], y - .012, y - .0045, steel, .0018))
    add(plate('Upper jaw', [(B - .034, .053), (B - .004, .055), (B - .004, .059), (B - .034, .058)], y - .016, y + .004, steel, .0012))
    add(plate('Flint', [(B - .026, .0455), (B + .004, .047), (B + .011, .0495), (B + .004, .052), (B - .026, .0525)], y - .013, y + .002, flint, .0004))
    add(wire('Jaw screw', [(B - .024, y - .006, .040), (B - .024, y - .006, .072)], .0032, steel))
    add(plate('Screw head', [(B - .029, .070), (B - .019, .070), (B - .019, .080), (B - .029, .080)], y - .0075, y - .0045, steel, .001))
    add(plate('Steel', [(B + .034, .006), (B + .040, .008), (B + .036, .024), (B + .026, .046), (B + .020, .050), (B + .018, .046), (B + .026, .026)], y - .016, y + .004, steel, .0008))
    add(plate('Pan', [(B + .004, -.002), (B + .044, -.002), (B + .046, .006), (B + .002, .006)], y - .017, y + .008, steel, .002))
    add(wire('Steel spring', [(B + .056, y - .008, -.014), (B + .030, y - .008, -.017), (B + .016, y - .008, -.010), (B + .034, y - .008, -.007)], .0022, steel))
    for x, z in ((B - .029, -.012), (B - .092, -.016), (B + .052, -.016)):
        add(wire('Lock screw', [(x, y - .004, z), (x, y - .0145 if z == -.012 else y - .006, z)], .0045, steel))
    add(wire('Trigger guard', [(B - .185, 0, -.050), (B - .13, 0, -.044), (B - .105, 0, -.046), (B - .098, 0, -.072), (B - .060, 0, -.079), (B - .022, 0, -.070), (B - .016, 0, -.047), (B + .02, 0, -.0455), (B + .075, 0, -.0445)], .0028, brass, 2.6))
    add(wire('Trigger', [(B - .058, 0, -.040), (B - .056, 0, -.054), (B - .064, 0, -.066)], .0024, steel, 1.5))
    if bayonet:
        e, d = LENGTH, .036
        rear = e - 2.875 * INCH
        tip = rear + 15.875 * INCH
        root = tip - 11.875 * INCH
        add(loft('Socket', [(rear, 0, .0158, .0158), (rear + .006, 0, .0165, .0165), (e - .004, 0, .0160, .0160), (e, 0, .0168, .0168)], steel, 32, 2))
        add(wire('Elbow', [(e - .010, -.014, 0), (e - .006, -.026, 0), (e + .010, -d, 0), (root + .006, -d, 0)], .0062, steel))
        blade = [(root + (tip-root)*u, 1.1875*INCH*.5*scale)
                 for u, scale in ((0, .54), (.06, 1), (.5, .81), (.9, .46), (1, .04))]
        section = [(0, 1), (.18, .55), (.18, -.55), (0, -1), (-.18, -.55), (-.18, .55)]
        v = [(x, -d + w*y, w*z) for x,w in blade for y,z in section]
        faces = [tuple(range(6)), tuple(range(len(v)-6, len(v)))]
        for i in range(0, len(v)-6, 6):
            for j in range(6):
                a, b = i+j, i+(j+1)%6
                faces.append((a, a+6, b+6, b))
        add(mesh('Blade', v, faces, steel, 0, .0001))
    return parts


if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--') + 1]
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    musket()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = 'GPU', 128, True
    sc.world = bpy.data.worlds.new('w')
    sc.world.use_nodes = True
    next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.25, .27, .30, 1)
    floor = mesh('Table', [(-3, 1.2, -1.5), (5, 1.2, -1.5), (5, 1.2, 2), (-3, 1.2, 2)], [(0, 1, 2, 3)], material('Cloth', (.10, .09, .08), (.14, .13, .115), 0, .9, 40, .3))
    for at, p, size in (((.2, -1.6, 1.8), 60, .8), ((2.4, -1.2, .9), 30, .4)):
        l = bpy.data.objects.new('L', bpy.data.lights.new('L', 'AREA'))
        l.data.energy, l.data.size, l.location = p, size, at
        l.rotation_euler = (Vector((.8, 0, 0)) - l.location).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(l)
    cam = bpy.data.objects.new('C', bpy.data.cameras.new('C'))
    sc.collection.objects.link(cam)
    sc.camera, cam.data.type = cam, 'ORTHO'
    sc.view_settings.view_transform = 'AgX'
    for name, x, z, w, wh in (('', 1.0, -.01, 2.12, (2000, 300)), ('-lock', .42, -.01, .42, (2000, 1000))):
        cam.location, cam.data.ortho_scale = (x, -3, z + (.9 if name else 0)), w
        cam.rotation_euler = (Vector((x, 0, z)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.resolution_x, sc.render.resolution_y = wh
        sc.render.filepath = out.replace('.png', name + '.png')
        bpy.ops.render.render(write_still=True)
