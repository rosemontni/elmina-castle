"""Puts the people of townsfolk.py and a few guards of figures.py on the shore, in the lanes and on the sea battery (owner: Claude). Called by furnish.py.
Work on the shore and carrying on the head are recorded on this coast; who stands where is imagined."""
import os
import sys
from math import atan2, cos, pi, sin
from random import Random

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import render
from terrain import LINES, inland

WORK = '--without-work' not in sys.argv                              # the captives at work in the service yard
STILL = False                                                       # for the film: nobody caught in mid-step
FOLDER = os.environ.get('FOLK', 'C:/renders/folk')                   # made by townsfolk.py, one file for each person
STAFF = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'renders', 'figures', 'staff')
DRESS = 'Dress after an account of the coast printed in 1705 (Bosman). Face, colours and place are imagined.'
ABOUT = ['A fisher with a paddle and a cap of skin. ', 'A fisher. ', 'A man carrying firewood. Goods went on the head from the beach to the stores. ', 'A man carrying a small cask. Goods went on the head from the beach to the stores. ',
         'A woman carrying yams. ', 'A woman of the town. ', 'A woman with a calabash. ', 'An older man with a staff. ']


# colours of the light version, one for each part (the full version has its own materials)
CLOTH = {401: (.030, .045, .085), 402: (.42, .36, .26), 403: (.135, .085, .050), 404: (.075, .115, .185), 405: (.030, .045, .085), 406: (.26, .095, .050), 407: (.075, .115, .185), 408: (.50, .47, .40),
         411: (.40, .35, .26), 412: (.33, .275, .19), 413: (.40, .35, .26), 414: (.33, .275, .19), 415: (.40, .35, .26), 416: (.40, .35, .26)}
PART = {'Millet': (.40, .31, .15), 'Stone grey': (.16, .148, .13), 'Skin': (.085, .045, .028), 'Hair': (.008, .006, .005), 'Human': (.012, .008, .006), 'Upper cloth': (.50, .47, .40), 'Red band': (.30, .030, .022), 'Head ring': (.42, .36, .26), 'Basket': (.27, .18, .09), 'Yam': (.15, .09, .05),
        'Calabash': (.29, .17, .07), 'Cap skin': (.17, .10, .055), 'Stick': (.11, .075, .045), 'Rope': (.33, .25, .13), 'Hoop': (.13, .085, .045), 'Load wood': (.15, .095, .052), 'Paddle wood': (.17, .105, .055),
        'Coat wool': (.060, .072, .088), 'Coat facing': (.10, .088, .072), 'Shirt': (.52, .47, .37), 'Stockings': (.40, .37, .30), 'Breeches': (.27, .21, .135), 'Leather': (.035, .020, .011), 'Felt': (.016, .015, .013), 'Brass': (.28, .17, .06),
        'Musket steel': (.16, .16, .16), 'Musket walnut': (.10, .05, .025), 'Musket brass': (.28, .17, .06), 'Flint': (.05, .05, .05)}
GUARD_SKIN = (.36, .20, .13)
MOST = {'Skin': 1000, 'Cloth': 420, 'Upper cloth': 520, 'Coat wool': 560, 'Musket steel': 120, 'Red band': 60, 'Human': 40, 'Cap skin': 90, 'Felt': 170, 'Leather': 90, 'Stockings': 150, 'Breeches': 160, 'Shirt': 90, 'Yam': 14, 'Stick': 12, 'Rope': 50, 'Hoop': 60, 'Basket': 220,
        'Calabash': 180, 'Load wood': 200, 'Paddle wood': 110, 'Head ring': 60, 'Coat facing': 40, 'Musket walnut': 90}


def way_clear(x, y, room):
    """In the film the camera comes down along this line to the bridge."""
    for (ax, ay), (bx, by) in (((-14, -68), (.6, -46)), ((.6, -46), (3.0, -30))):
        u = min(1, max(0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)))
        if (x - ax - u * (bx - ax)) ** 2 + (y - ay - u * (by - ay)) ** 2 < room ** 2:
            return False
    return True


def light(o, dress):
    """Fewer faces for one part, one colour, and no skin where cloth hides it."""
    key = o.data.materials[0].name.split('.')[0]
    kind = next((k for k in sorted(MOST | PART, key=len, reverse=True) if key.startswith(k)), None)
    if key.startswith('Cloth'):
        kind, rgb = 'Cloth', CLOTH[int(key.split()[1])]
    else:
        rgb = CLOTH[411] if key.startswith('Upper cloth') and int(key.split()[-1]) > 410 else GUARD_SKIN if key.startswith('Skin') and int(key.split()[1]) < 400 else PART[kind]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    crown = bm.verts.layers.float.get('crown')
    paint = bm.verts.layers.float_color.new('paint')
    for v in bm.verts:
        v[paint] = (*(PART['Hair'] if crown and v[crown] > .4 else rgb), 1)
    if kind == 'Skin' and dress:
        round_ = [Vector((cos(k * pi / 4), sin(k * pi / 4), 0)) for k in range(8)]
        under = {v for v in bm.verts if all(dress.ray_cast(v.co + Vector((0, 0, h)), d, .6)[0] for h in (-.05, 0, .05) for d in round_)}
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v in under for v in f.verts)], context='FACES')
        o['under'] = len(under)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    most, now = MOST.get(kind, 24), len(o.data.polygons)
    if now > most:
        d = o.modifiers.new('d', 'DECIMATE')
        d.ratio = most / now
        o.data = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        o.modifiers.clear()
    o.data.materials.clear()
    o.data.materials.append(bpy.data.materials.get('F_FOLK') or bpy.data.materials.new('F_FOLK'))
    o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons))


def one(name, file, about, web):
    """All parts of a figure as one mesh, in model units."""
    if name in bpy.data.meshes:
        return bpy.data.meshes[name]
    with bpy.data.libraries.load(os.path.abspath(file)) as (src, dst):
        dst.objects = src.objects
    parts = [o for o in dst.objects if o.type == 'MESH']
    col = bpy.data.collections.new('t')
    bpy.context.scene.collection.children.link(col)
    for o in parts:
        o.parent = None
        col.objects.link(o)
    bpy.context.view_layer.update()
    if web:
        for o in [o for o in parts if o.name.startswith('Hair')]:      # the scalp gets the colour of the hair instead
            parts.remove(o)
            bpy.data.objects.remove(o)
        v, f = [], []
        for o in parts:
            if o.data.materials[0].name.startswith(('Cloth', 'Upper cloth', 'Coat wool', 'Breeches', 'Stockings', 'Leather')):
                n = len(v)
                v += [p.co.copy() for p in o.data.vertices]
                f += [[n + i for i in p.vertices] for p in o.data.polygons]
        dress = BVHTree.FromPolygons(v, f)
        for o in parts:
            light(o, dress)
        print(name, sum(len(o.data.polygons) for o in parts), 'triangles, skin points under cloth', next((o['under'] for o in parts if 'under' in o), 0), flush=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    me = parts[0].data
    me.transform(Matrix.Scale(1 / 7, 4) @ parts[0].matrix_world)
    if web:
        me.color_attributes.active_color = me.color_attributes['paint']
    me.name, me['mark'], me['about'] = name, 'I', about
    for o in list(col.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(col)
    return me


def add(F, web=False):
    if not os.path.isdir(FOLDER):
        return print('no people: run townsfolk.py first')
    rng = Random(1705)
    folk = [one('Folk %d' % i, '%s/f%d.blend' % (FOLDER, i), ABOUT[i] + DRESS, web) for i in range(8)]
    houses = [(o.matrix_world.inverted(), o.data.vertices and [max(abs(v.co[k]) for v in o.data.vertices) for k in (0, 1)]) for o in F.layer().objects if o.name.startswith(('House', 'Canoe'))]
    stood = []

    def put(i, x, y, turn, room=.75):
        """turn: where the person looks, as an angle from +x."""
        if STILL and i not in (1, 5, 7):
            i, turn = (1, 5, 7)[len(stood) % 3], turn + 2.4 * len(stood)
        p = Vector((x, y, 0)) / 7
        for inv, (a, b) in houses:
            q = inv @ p
            if abs(q.x) < a + .05 and abs(q.y) < b + .05:
                return False
        if STILL and not way_clear(x, y, 4.5):
            return False
        if inland(x, y) < 1 or any((x - u) ** 2 + (y - v) ** 2 < room ** 2 for u, v in stood):
            return False
        stood.append((x, y))
        F.stand(folk[i], x, y, render.ground(x, y) + .005, turn + pi / 2, s=rng.uniform(.96, 1.04), name='Folk')
        return True

    n = 0
    while n < 20:                                                    # at the canoes
        x, y = rng.uniform(80, 98), rng.uniform(-64, 14)
        if 3 < inland(x, y) < 13:
            n += put(rng.choice((0, 1, 1, 0, 5, 6, 4)), x, y, rng.choice((0, pi / 2, -pi / 2, pi)) + rng.uniform(-.6, .6), 1.4)
    path = [(80, -57), (58, -47), (30, -42), (9, -36)]                # from the beach to the entrance, loads one way
    for k in range(0, 13, 3 if STILL else 1):
        t = (k + rng.uniform(.1, .7)) / 13 * 2.999
        a, b = path[int(t)], path[int(t) + 1]
        d, u = (b[0] - a[0], b[1] - a[1]), t % 1
        there = k % 4 != 3
        put((3, 2, 3, 1, 4)[k % 5] if there else 1, a[0] + d[0] * u + rng.uniform(-.8, .8), a[1] + d[1] * u + (1.1 if there else -1.1) + rng.uniform(-.4, .4), atan2(d[1], d[0]) + (0 if there else pi))
    for name, many in (('main_lane_from_gate', 15), ('main_lane_west', 12), ('cross_lane_near_town_centre', 9), ('cross_lane_west', 6), ('lane_near_bridge', 5)):
        pts = LINES[name]
        for k in range(many):
            t = rng.uniform(0, len(pts) - 1.001)
            a, b = pts[int(t)], pts[int(t) + 1]
            way = atan2(b[1] - a[1], b[0] - a[0]) + rng.choice((0, pi))
            u, off = t % 1, rng.uniform(.2, .7)
            put(rng.choice((2, 4, 6, 4, 6, 0, 3)), a[0] + (b[0] - a[0]) * u + sin(way) * off, a[1] + (b[1] - a[1]) * u - cos(way) * off, way + rng.uniform(-.1, .1))
    for x, y in ((-20, -45), (34, -50), (52, -44), (-46, -50), (20, -47), (-6, -52), (66, -62), (-62, -56)):      # talking, two or three together
        m, a0 = rng.choice((2, 3)), rng.uniform(0, 6)
        for k in range(m):
            a = a0 + k * 2 * pi / m
            put(rng.choice((1, 5, 7, 5, 1)), x + .62 * cos(a), y + .62 * sin(a), a + pi, .5)
    a, d, L, deck = F.DECK                                           # over the bridge and up to the fort
    way = atan2(d.y, d.x)
    for k, i in enumerate((2, 3, 1, 4, 6)):
        q = a + d * (L * (.12 + .17 * k) + rng.uniform(-1, 1)) + Vector((-d.y, d.x)) * rng.choice((-.7, .7))
        F.stand(folk[i], q.x, q.y, deck + .005, way + pi / 2 + (pi if k % 2 else 0), s=rng.uniform(.96, 1.04), name='Folk')
    from life import PATHS
    for pts, many in ((PATHS[1][0], 13), (PATHS[2][0], 4), (PATHS[0][0], 12)):
        for k in range(many):
            t = (k + rng.uniform(.1, .9)) / many * (len(pts) - 1.001)
            p, q = pts[int(t)], pts[int(t) + 1]
            turn, off = atan2(q[1] - p[1], q[0] - p[0]) + rng.choice((0, pi)), rng.uniform(.2, .8)
            put(rng.choice((2, 4, 3, 1, 6, 3)), p[0] + (q[0] - p[0]) * (t % 1) + sin(turn) * off, p[1] + (q[1] - p[1]) * (t % 1) - cos(turn) * off, turn)
    guard = 'Soldier of the garrison. The dress is imagined after Dutch pictures of 1750 to 1790; none of Elmina was found.'
    for k, (name, x, y, z, turn) in enumerate((('Outer sentry', 8.6, -33.2, None, -pi / 2), ('Stair sentry', 63.2, 31.5, 5.72, pi / 2), ('Court sentry', 56.4, 33.4, 5.72, pi / 2 + .5))):
        me = one('Guard %d' % k, os.path.join(STAFF, name + '.blend'), guard, web)
        z = render.ground(x, y) if z is None else z
        hit, p, *_ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((x, y, z + 1)) / 7, Vector((0, 0, -1)), distance=2 / 7)
        F.stand(me, x, y, p.z * 7 if hit else z, turn + pi / 2, name='Guard')
    about = {'Patrol 1': 'Soldier on patrol, with the musket on the shoulder. ', 'Patrol 2': 'Soldier on patrol, with the musket on the shoulder. ', 'Post': 'Sentry at a post. ',
             'Rammer': 'Man at a gun with a rammer and sponge. ', 'Bucket': 'Man at a gun with a bucket of water for the sponge. ', 'Gunner': 'Gunner with a linstock, a staff that holds the burning match. '}
    work_note = 'The faces, the place and this moment are imagined, and the group does not stand for a number.'
    let_out = 'Captive at work. By an instruction of 5 December 1710, healthy captives of the castle were let out to work by day and counted morning and evening (Postma 1970, pp. 270 to 272). Shown here in the 1770s as an assumption. '
    millet = 'Captive grinding millet. By an instruction of 5 December 1710, women ground and boiled millet for the captives on the Kattenplaats (Postma 1970, p. 271). A plan of 1774 gives this name to the service yard. Shown here in the 1770s as an assumption. '
    for i, x, y, turn in () if not WORK else ((8, -46.6, -5.6, 1.9), (9, -44.5, -4.4, 2.7), (10, -47.0, -.9, -.9), (11, -49.6, 2.0, -.75), (12, -44.4, 2.4, -2.0), (13, -47.4, 9.0, -1.4)):
        me = one('Captive %d' % i, '%s/f%d.blend' % (FOLDER, i), (millet if i in (8, 9) else millet.replace('grinding millet', 'cooking') if i == 10 else let_out + 'The task is imagined. ') + work_note, web)
        me['mark'] = 'E'
        hit, p, *_ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((x, y, -1.2)) / 7, Vector((0, 0, -1)), distance=3 / 7)
        F.stand(me, x, y, p.z * 7 if hit else -3, turn + pi / 2, name='Folk')
    count = 'The castle had 43 soldiers in 1736 (WIC 488, in Postma 1970, p. 39) and 58 on the staff roll of 1788 (Nationaal Archief, 1.05.01.02, 153A). For the 1770s no number was found. Posts, tasks and faces are imagined, and the dress follows Dutch pictures of 1750 to 1790.'
    made = {k: one(k, os.path.join(STAFF, k + '.blend'), v + count, web) for k, v in about.items()}
    for me in made.values():
        me['mark'] = 'I'
    duty = [('Post', 66.2, -26.0, .2, 0), ('Post', -65.6, 30.2, .9, 2.6), ('Post', -66.0, -14.6, 2.0, -1.9), ('Post', -22.0, 29.2, 4.6, pi / 2), ('Post', -25.9, 16.6, 17.3, -.5), ('Post', .4, -8.6, 16.8, -pi / 2), ('Post', 67.0, 9.0, 5.3, 0),
            ('Post', 31.0, -6.7, 4.4, -pi / 2), *([('Post', -42.6, -1.2, -3.0, 2.8)] if WORK else [])]
    duty += [('Patrol %d' % (1 + k % 2), 63.0 + .8 * (k % 2), 8.0 + 1.5 * (k // 2), 5.3, pi / 2) for k in range(4)]
    for key, crew in (('E 11', 'Rammer Bucket Gunner'), ('C q', 'Rammer Gunner')):
        g = next(g for g in F.GUNS if g['no'] == key)
        n = Vector(g['out']).normalized()
        q, look = Vector((-n.y, n.x)), atan2(n.y, n.x)
        for who, back, off, turn in (('Rammer', 1.15, 1.0, look - pi / 2), ('Bucket', 1.5, -1.15, look + pi / 2 - .3), ('Gunner', 3.3, .95, look)):
            if who in crew:
                duty.append((who, g['x'] - n.x * (g['thick'] + back) + q.x * off, g['y'] - n.y * (g['thick'] + back) + q.y * off, g['z'], turn))
    a, d, L, deck = F.DECK
    duty += [('Post', a.x + d.x * 1.5 + d.y * 1.1, a.y + d.y * 1.5 - d.x * 1.1, deck, atan2(d.y, d.x))]
    dg = bpy.context.evaluated_depsgraph_get()
    for who, x, y, z, turn in duty:
        hit, p, *_ = bpy.context.scene.ray_cast(dg, Vector((x, y, z + 1.2)) / 7, Vector((0, 0, -1)), distance=2.4 / 7)
        print('duty %-9s %6.1f %6.1f floor %.2f of %.2f %s' % (who, x, y, p.z * 7, z, '' if hit else 'NO FLOOR'))
        F.stand(made[who], x, y, p.z * 7 if hit else z, turn + pi / 2, s=rng.uniform(.97, 1.03), name='Guard')
    print('people:', len(stood), 'and', 3 + len(duty), 'soldiers', flush=True)

