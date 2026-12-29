"""People for the castle film: bodies from MPFB (MakeHuman, CC0 assets), posed on a skeleton, with cloth simulated on them (owner: Claude).
Needs the MPFB add-on 2.0.18 with the MakeHuman system assets. Faces are generated and show no real person.
Dress is plain cloth wrapped round the body; its look is estimated, see elmina/SOURCES.md.
  blender -b --python-exit-code 1 -P elmina/figures.py -- OUT.blend [--test OUT.png]"""
import math
import time
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

P = 'mixamorig:'


def tools():
    import addon_utils
    addon_utils.enable('bl_ext.user_default.mpfb')
    from bl_ext.user_default.mpfb.services.humanservice import HumanService
    from bl_ext.user_default.mpfb.services.locationservice import LocationService
    from bl_ext.user_default.mpfb.services.targetservice import TargetService
    return HumanService, TargetService, LocationService


# ---------------------------------------------------------------- materials
def node(t, kind, **values):
    n = t.nodes.new('ShaderNode' + kind)
    for k, v in values.items():
        if k in n.inputs:
            n.inputs[k].default_value = v
        else:
            setattr(n, k, v)
    return n


def skin(name, image, tone, wet, color=.80):
    """Skin with pores, uneven gloss and light passing through; the scalp carries very short hair."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    p = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    img = node(t, 'TexImage', image=bpy.data.images.load(image, check_existing=True))
    rest = node(t, 'Attribute', attribute_name='rest')
    hue = node(t, 'HueSaturation', Hue=.505, Saturation=color, Value=tone)
    t.links.new(img.outputs['Color'], hue.inputs['Color'])
    blot = node(t, 'TexNoise', Scale=14, Detail=4)
    pores = node(t, 'TexVoronoi', Scale=620)
    lines = node(t, 'TexNoise', Scale=230, Detail=3)
    stubble = node(t, 'TexNoise', Scale=900, Detail=1)
    for n in (blot, pores, lines, stubble):
        t.links.new(rest.outputs['Vector'], n.inputs['Vector'])
    shade = node(t, 'MapRange', **{'From Min': .3, 'From Max': .7, 'To Min': .78, 'To Max': 1.12})
    t.links.new(blot.outputs['Fac'], shade.inputs['Value'])
    mul = node(t, 'Mix', data_type='RGBA', blend_type='MULTIPLY')
    mul.inputs[0].default_value = 1
    t.links.new(hue.outputs['Color'], mul.inputs[6])
    t.links.new(shade.outputs['Result'], mul.inputs[7])
    scalp = node(t, 'Attribute', attribute_name='crown')
    edge = node(t, 'MapRange', **{'From Min': .42, 'From Max': 1.02, 'To Max': .90})
    ragged = node(t, 'Math', operation='MULTIPLY_ADD')
    ragged.inputs[1].default_value, ragged.inputs[2].default_value = .22, -.11
    t.links.new(lines.outputs['Fac'], ragged.inputs[0])
    front = node(t, 'Math', operation='ADD')
    t.links.new(ragged.outputs[0], front.inputs[0])
    t.links.new(scalp.outputs['Fac'], front.inputs[1])
    t.links.new(front.outputs[0], edge.inputs['Value'])
    hair = node(t, 'Mix', data_type='RGBA')
    t.links.new(edge.outputs['Result'], hair.inputs[0])
    t.links.new(mul.outputs[2], hair.inputs[6])
    hair.inputs[7].default_value = (.020, .016, .013, 1)
    t.links.new(hair.outputs[2], p.inputs['Base Color'])
    gloss = node(t, 'MapRange', **{'From Min': .35, 'From Max': .65, 'To Min': .82 - .16 * wet, 'To Max': .70 - .18 * wet})
    t.links.new(blot.outputs['Fac'], gloss.inputs['Value'])
    rough = node(t, 'Math', operation='MAXIMUM')
    t.links.new(gloss.outputs['Result'], rough.inputs[0])
    t.links.new(edge.outputs['Result'], rough.inputs[1])
    t.links.new(rough.outputs[0], p.inputs['Roughness'])
    p.inputs['Subsurface Weight'].default_value = .10
    p.inputs['Subsurface Radius'].default_value = (.9, .32, .16)
    p.inputs['Subsurface Scale'].default_value = .006
    p.inputs['Specular IOR Level'].default_value = .30
    b1 = node(t, 'Bump', Strength=.45, Distance=.0008)
    b2 = node(t, 'Bump', Strength=.50, Distance=.0010)
    b3 = node(t, 'Bump', Strength=.8, Distance=.0016)
    t.links.new(pores.outputs['Distance'], b1.inputs['Height'])
    t.links.new(lines.outputs['Fac'], b2.inputs['Height'])
    t.links.new(b1.outputs['Normal'], b2.inputs['Normal'])
    stubble.inputs['Scale'].default_value = 420
    grain = node(t, 'Math', operation='MULTIPLY')
    t.links.new(stubble.outputs['Fac'], grain.inputs[0])
    t.links.new(edge.outputs['Result'], grain.inputs[1])
    t.links.new(grain.outputs[0], b3.inputs['Height'])
    t.links.new(b2.outputs['Normal'], b3.inputs['Normal'])
    t.links.new(b3.outputs['Normal'], p.inputs['Normal'])
    return m


def cloth(name, color, thread=.0016, stripe=None, worn=.5):
    """Hand-woven cloth: two threads crossing, uneven dye, soiled patches, a soft edge of fibres."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    p = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    uv = node(t, 'UVMap')                                            # metres along and across the cloth
    split = node(t, 'SeparateXYZ')
    t.links.new(uv.outputs['UV'], split.inputs['Vector'])
    waves = []
    for axis in 'XY':
        k = node(t, 'Math', operation='MULTIPLY')
        k.inputs[1].default_value = math.tau / thread
        t.links.new(split.outputs[axis], k.inputs[0])
        s = node(t, 'Math', operation='SINE')
        t.links.new(k.outputs[0], s.inputs[0])
        waves.append(s)
    weave = node(t, 'Math', operation='MULTIPLY')
    t.links.new(waves[0].outputs[0], weave.inputs[0])
    t.links.new(waves[1].outputs[0], weave.inputs[1])
    slub = node(t, 'TexNoise', Scale=1, Detail=3)
    stretch = node(t, 'Mapping', Scale=(300, 45, 1))
    t.links.new(uv.outputs['UV'], stretch.inputs['Vector'])
    t.links.new(stretch.outputs['Vector'], slub.inputs['Vector'])
    weft, turned = node(t, 'TexNoise', Scale=1, Detail=3), node(t, 'Mapping', Scale=(45, 300, 1))
    t.links.new(uv.outputs['UV'], turned.inputs['Vector'])
    t.links.new(turned.outputs['Vector'], weft.inputs['Vector'])
    both = node(t, 'Math', operation='MULTIPLY_ADD')
    both.inputs[1].default_value = both.inputs[2].default_value = .5
    t.links.new(slub.outputs['Fac'], both.inputs[0])
    half = node(t, 'Math', operation='MULTIPLY')
    half.inputs[1].default_value = .5
    t.links.new(weft.outputs['Fac'], half.inputs[0])
    t.links.new(half.outputs[0], both.inputs[2])
    soil = node(t, 'TexNoise', Scale=5.5, Detail=6, Roughness=.62)
    t.links.new(uv.outputs['UV'], soil.inputs['Vector'])
    dark = [c * (.42 + .3 * (1 - worn)) for c in color]
    ramp = node(t, 'ValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = .34, .62
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*dark, 1), (*color, 1)
    t.links.new(soil.outputs['Fac'], ramp.inputs['Fac'])
    last = ramp.outputs['Color']
    if stripe:
        k = node(t, 'Math', operation='PINGPONG')
        k.inputs[1].default_value = .055
        t.links.new(split.outputs['X'], k.inputs[0])
        g = node(t, 'Math', operation='LESS_THAN')
        g.inputs[1].default_value = .011
        t.links.new(k.outputs[0], g.inputs[0])
        x = node(t, 'Mix', data_type='RGBA')
        t.links.new(g.outputs[0], x.inputs[0])
        t.links.new(last, x.inputs[6])
        x.inputs[7].default_value = (*stripe, 1)
        last = x.outputs[2]
    y = node(t, 'Mix', data_type='RGBA', blend_type='MULTIPLY')
    y.inputs[0].default_value = .55
    t.links.new(last, y.inputs[6])
    t.links.new(both.outputs[0], y.inputs[7])
    t.links.new(y.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .92
    p.inputs['Specular IOR Level'].default_value = .2
    p.inputs['Sheen Weight'].default_value, p.inputs['Sheen Roughness'].default_value = .10, .5
    b1 = node(t, 'Bump', Strength=.35, Distance=.0004)
    b2 = node(t, 'Bump', Strength=.35, Distance=.0008)
    t.links.new(weave.outputs[0], b1.inputs['Height'])
    t.links.new(both.outputs[0], b2.inputs['Height'])
    t.links.new(b1.outputs['Normal'], b2.inputs['Normal'])
    t.links.new(b2.outputs['Normal'], p.inputs['Normal'])
    return m


# ---------------------------------------------------------------- body
ONE, WAY = ('decr', 'incr'), ('down', 'up')
FACE = {'nose': {'nose-hump': ONE, 'nose-point-width': ONE, 'nose-scale-horiz': ONE, 'nose-scale-vert': ONE, 'nose-flaring': ONE, 'nose-point': WAY},
        'chin': {'chin-width': ONE, 'chin-height': ONE, 'chin-prominent': ONE, 'chin-bones': ONE},
        'mouth': {'mouth-scale-horiz': ONE, 'mouth-lowerlip-volume': ONE, 'mouth-lowerlip-height': ONE},
        'cheek': {'cheek-bones': ONE, 'cheek-volume': ONE}, 'eyes': {'eye-scale': ONE, 'eye-bag': ONE},
        'eyebrows': {'eyebrows-trans': WAY, 'eyebrows-angle': WAY}, 'forehead': {'forehead-scale-vert': ONE},
        'head': {'head-fat': ONE, 'head-scale-horiz': ONE, 'head-scale-vert': ONE}}


def person(seed, sex, height, age=.55, weight=.34, muscle=.48, tone=.62, wet=.6, race='african', hair=None, eyes_shut=.45, face=.38, breadth=0):
    """Body with skeleton, standing at the origin and looking towards -y. Metres."""
    HS, TS, LS = tools()
    rng = random.Random(seed)
    d = TS.get_default_macro_info_dict()
    d.update(gender=1.0 if sex == 'm' else 0.0, age=age, weight=weight, muscle=muscle, proportions=rng.uniform(.35, .65), cupsize=.4)
    d['race'] = {k: float(k == race) for k in ('african', 'asian', 'caucasian')}
    b = HS.create_human(macro_detail_dict=d, scale=.1)
    eyes = HS.add_mhclo_asset(LS.get_user_data('eyes/high-poly/high-poly.mhclo'), b, asset_type='Eyes', subdiv_levels=0)
    for side in ('left', 'right'):
        TS.load_target(b, LS.get_mpfb_data(f'targets/expression/units/{race}/eye-{side}-closure.target.gz'), weight=eyes_shut, name='shut-' + side)
    for kind in ('measure-shoulder-dist', 'torso-scale-horiz', 'hip-scale-horiz'):      # broad or narrow in the shoulders: -1 to 1
        if breadth:
            TS.load_target(b, LS.get_mpfb_data(f'targets/{"hip" if kind[0] == "h" else "torso"}/{kind}-{ONE[breadth > 0]}.target.gz'), weight=abs(breadth) * (.5 if kind[0] == 'h' else 1), name=kind)
    for part, kinds in FACE.items():                                  # nobody has the same face
        for kind, ends in kinds.items():
            v = rng.gauss(0, face)
            v = max(-.8, min(.8, v)) * (.5 if part == 'head' else 1)
            for q in ('l-', 'r-') if part in ('cheek', 'eyes') else ('',):
                TS.load_target(b, LS.get_mpfb_data(f'targets/{part}/{q}{kind}-{ends[v > 0]}.target.gz'), weight=abs(v), name=f'{q}{kind}')
    extra = [HS.add_mhclo_asset(LS.get_user_data(f'hair/{hair}/{hair}.mhclo'), b, asset_type='Hair', subdiv_levels=0)] if hair else []
    rig = HS.add_builtin_rig(b, 'mixamo')
    for o in (b, eyes, *extra):                                              # keep the shape, drop the sliders
        if o.data.shape_keys:
            o.shape_key_add(name='mix', from_mix=True)
            co = np.empty(len(o.data.vertices) * 3, np.float32)
            o.data.shape_keys.key_blocks['mix'].data.foreach_get('co', co)
            o.shape_key_clear()
            o.data.vertices.foreach_set('co', co)
    age_name = 'old' if age > .78 else 'middleage' if age > .62 else 'young'
    who = f'{age_name}_{race}_{"male" if sex == "m" else "female"}'
    folder = LS.get_user_data('skins/' + who)
    import glob
    image = next(f for f in glob.glob(folder + '/*.png'))
    b.data.materials.clear()
    b.data.materials.append(skin('Skin %d' % seed, image, tone, wet, .80 if race == 'african' else 1.12))
    for f in b.data.polygons:
        f.material_index, f.use_smooth = 0, True
    co = np.empty(len(b.data.vertices) * 3, np.float32)
    b.data.vertices.foreach_get('co', co)
    for o in (b,):
        a = o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT')
        a.data.foreach_set('vector', co)
    s = b.data.attributes.new('crown', 'FLOAT', 'POINT')
    g = b.vertex_groups['scalp'].index
    w = np.array([next((x.weight for x in v.groups if x.group == g), 0) for v in b.data.vertices], np.float32)
    for _ in range(7):                                               # soft hairline
        near = np.zeros((len(w), 2))
        for e in b.data.edges:
            i, j = e.vertices
            near[i] += w[j], 1
            near[j] += w[i], 1
        w = .5 * w + .5 * near[:, 0] / np.maximum(near[:, 1], 1)
    s.data.foreach_set('value', w.astype(np.float32))
    for o in (eyes, *extra):                                         # eyes and hair go with the head
        o.vertex_groups.clear()
        o.vertex_groups.new(name=P + 'Head').add(list(range(len(o.data.vertices))), 1, 'REPLACE')
        for m in [m for m in o.modifiers if m.type == 'ARMATURE']:
            o.modifiers.remove(m)
        o.modifiers.new('Armature', 'ARMATURE').object = rig
    k = height / max(v.co.z for v in b.data.vertices if v.index < 13380)
    rig.scale = (k, k, k)
    bpy.context.view_layer.update()
    return {'body': b, 'eyes': eyes, 'extra': extra, 'rig': rig, 'k': k, 'H': height, 'rng': rng}


# ---------------------------------------------------------------- pose: every bone gets a direction
class Pose:
    def __init__(self, who):
        self.rig, self.k = who['rig'], who['k']
        self.bones = {b.name.replace(P, ''): b for b in self.rig.data.bones}
        self.turn, self.at, self.root = {}, {}, Vector()
        self.walk()

    def order(self):
        todo = [b for b in self.rig.data.bones if not b.parent]
        while todo:
            b = todo.pop(0)
            yield b
            todo += list(b.children)

    def walk(self):
        """Place all bones: rest shape, turned as asked."""
        self.basis = {}
        for b in self.order():
            n = b.name.replace(P, '')
            m = self.at[b.parent.name.replace(P, '')] @ b.parent.matrix_local.inverted() @ b.matrix_local if b.parent else Matrix.Translation(self.root) @ b.matrix_local
            q0 = m.to_quaternion()
            q = q0
            if n in self.turn:
                kind, v, roll = self.turn[n]
                if kind == 'aim':
                    q = (q0 @ Vector((0, 1, 0))).rotation_difference(v) @ q0
                    q = q @ Quaternion((0, 1, 0), roll)
                else:
                    q = q0 @ v
            self.at[n] = Matrix.Translation(m.translation) @ q.to_matrix().to_4x4()
            self.basis[b.name] = (q0.inverted() @ q, self.root.copy() if not b.parent else None)

    def aim(self, name, direction, roll=0):
        self.turn[name] = ('aim', Vector(direction).normalized(), roll)

    def spin(self, name, axis, degrees):
        self.turn[name] = ('spin', Quaternion(axis, math.radians(degrees)), 0)

    def limb(self, upper, lower, target, pole):
        """Two bones reach a point, bending towards the pole. Points in metres."""
        self.walk()
        a, c, L1, L2 = self.at[upper].translation, Vector(target) / self.k, self.bones[upper].length, self.bones[lower].length
        d = c - a
        r = min(d.length, .999 * (L1 + L2))
        x = d.normalized()
        y = Vector(pole) / self.k - a
        y = (y - x * y.dot(x)).normalized()
        u = (L1 * L1 + r * r - L2 * L2) / (2 * r)
        mid = a + x * u + y * math.sqrt(max(0, L1 * L1 - u * u))
        self.aim(upper, mid - a)
        self.aim(lower, a + x * r - mid)
        self.walk()

    def hand(self, side, direction, palm, curl=20):
        """Point the hand, turn its palm, close the fingers towards the palm."""
        b = self.bones
        h = b[side + 'Hand']
        along = (b[side + 'HandMiddle1'].head_local - h.head_local).normalized()
        n = (b[side + 'HandIndex1'].head_local - b[side + 'HandPinky1'].head_local).cross(along) * (1 if side == 'Left' else -1)
        n = (n - along * n.dot(along)).normalized()
        if n.z > 0:                                                   # the palms look down when the body stands with its arms out
            n = -n
        self.aim(side + 'Hand', direction)
        self.walk()
        q = self.at[side + 'Hand'].to_quaternion() @ h.matrix_local.to_quaternion().inverted()
        y, now, want = Vector(direction).normalized(), q @ n, Vector(palm)
        want = (want - y * want.dot(y)).normalized()
        now = (now - y * now.dot(y)).normalized()
        roll = math.atan2(now.cross(want).dot(y), now.dot(want))
        self.aim(side + 'Hand', direction, roll)
        for f in ('Index', 'Middle', 'Ring', 'Pinky'):
            for j in (1, 2, 3):
                o = b[f'{side}Hand{f}{j}']
                axis = o.matrix_local.to_3x3().inverted() @ (o.tail_local - o.head_local).cross(n)
                self.spin(o.name.replace(P, ''), axis.normalized(), curl * (.8 if j == 1 else 1.1))
        for j in (1, 2, 3):
            o = b[f'{side}HandThumb{j}']
            axis = o.matrix_local.to_3x3().inverted() @ (o.tail_local - o.head_local).cross(n)
            self.spin(o.name.replace(P, ''), axis.normalized(), curl * .45)
        self.walk()
        if curl < 50:                                                 # an idle thumb lies along the hand, a little towards the palm
            for j in (1, 2, 3):
                d = self.at[f'{side}HandThumb{j}'].to_quaternion() @ Vector((0, 1, 0))
                self.aim(f'{side}HandThumb{j}', d * .45 + y * .55 + want * .22)
                self.walk()

    def key(self, frame):
        self.walk()
        for b in self.rig.pose.bones:
            q, move = self.basis[b.name]
            b.rotation_mode = 'QUATERNION'
            b.rotation_quaternion = q
            b.keyframe_insert('rotation_quaternion', frame=frame)
            if move is not None:
                b.location = b.bone.matrix_local.to_3x3().inverted() @ move
                b.keyframe_insert('location', frame=frame)


def sit(who, arms='shins', bow=.6, lean=0, open_=.085, feet=.30, look=0, down=(0, 0), elbow=.5, hunch=0):
    """On the floor with the knees drawn up. down: how far hips and feet still hang above the floor."""
    p, H, k = Pose(who), who['H'], who['k']
    p.want = {}
    s = H / 1.65
    hip = p.bones['Hips'].head_local
    p.root = Vector((0, 0, .112 * s / k - down[0] / k - hip.z + (hip.z - p.bones['LeftUpLeg'].head_local.z)))
    p.aim('Hips', (lean * .3, .46, 1))
    p.aim('Spine', (lean * .5, .22, 1))
    p.aim('Spine1', (lean * .7, .02 - .16 * bow, 1))
    p.aim('Spine2', (lean * .8, -.24 - .34 * bow, 1))
    p.aim('Neck', (lean * .6 + look * .15, -.55 - .7 * bow, 1))
    p.aim('Head', (lean * .4 + look * .2, -.15 - 1.0 * bow, 1), look * .6)
    for side, x in (('Left', 1), ('Right', -1)):
        ankle = Vector((x * open_ * s, -feet * s, .085 * s - down[1]))
        p.limb(side + 'UpLeg', side + 'Leg', ankle, (x * (open_ + .06) * s, -.6 * s, 2 * s))
        p.aim(side + 'Foot', (x * .12, -1, -.36))
        p.aim(side + 'ToeBase', (x * .08, -1, -.04))
    p.over = arms in ('knees', 'rest')
    p.walk()
    for side, x in (('Left', 1), ('Right', -1)):                      # shoulders drawn forward and in
        d = p.at[side + 'Shoulder'].to_quaternion() @ Vector((0, 1, 0))
        p.aim(side + 'Shoulder', d + Vector((-x * .55 * hunch, -.9 * hunch, .10 * hunch)))
    p.walk()
    for side, x in (('Left', 1), ('Right', -1)):
        knee, other = p.at[side + 'Leg'].translation * k, p.at[('Right' if x > 0 else 'Left') + 'Leg'].translation * k
        ankle = p.at[side + 'Foot'].translation * k
        front = min(p.at['LeftArm'].translation.y, p.at['RightArm'].translation.y) * k      # the hands stay in front of the chest, where they can be seen
        if arms == 'shins':
            t = knee.lerp(ankle, .42 + .05 * x)
            t = Vector((x * .01 * s, min(t.y - (.085 + .02 * x) * s, front - (.13 + .02 * x) * s), t.z))
            p.limb(side + 'Arm', side + 'ForeArm', t, (x * elbow * s, -.1 * s, .25 * s))
            p.hand(side, (-x * .9, .05, -.30), (0, 1, 0), 26)
        elif arms == 'wide':                                         # on the way down: clear of the cloth
            p.limb(side + 'Arm', side + 'ForeArm', (x * .42 * s, -(feet + .22) * s, .52 * s), (x * .9 * s, 0, .4 * s))
        elif arms == 'knees':
            t = Vector((other.x * .55, min(knee.y - (.02 + .03 * x) * s, front - (.165 + .03 * x) * s), knee.z + (.085 + .028 * x) * s))
            p.limb(side + 'Arm', side + 'ForeArm', t, (x * (elbow + .1) * s, -.35 * s, (.35 + .35 * (.55 - elbow)) * s))
            p.hand(side, (-x, .05, -.22), (0, .1, -1), 20)
        else:                                                        # forearms over the knees, the hands hanging in front
            t = Vector((x * .030 * s, min(knee.y - (.165 + .022 * x) * s, front - (.185 + .022 * x) * s), knee.z - (.030 + .012 * x) * s))
            p.limb(side + 'Arm', side + 'ForeArm', t, (x * (elbow + .25) * s, -.55 * s, .75 * s))
            p.hand(side, (-x * .75, -.28, -.55), (0, .75, -.6), 20)
        p.want[side] = Vector(t) if arms != 'wide' else None
    return p


def lie(who, bend=1, hand=1):
    """On the right side and narrow, as people lie who have little room: legs almost straight, the lower arm folded up in front
    of the chest, the upper one along the thigh. The skeleton itself is turned to lie down afterwards."""
    p, s = Pose(who), who['H'] / 1.65
    z = p.bones['Hips'].head_local.z * who['k']
    p.aim('Hips', (0, 0, 1))
    p.aim('Spine1', (0, -.05, 1))
    p.aim('Spine2', (.02, -.06, 1))
    p.aim('Neck', (-.34, -.06, 1))
    p.aim('Head', (-.52, -.05, 1), .12 * (hand - 1))
    p.limb('LeftUpLeg', 'LeftLeg', (-.03 * s, .030 * bend * s, z - .862 * s), (.0, -2, z - .3))
    p.limb('RightUpLeg', 'RightLeg', (-.12 * s, .045 * bend * s, z - .856 * s), (-.05, -2, z - .3))
    p.aim('LeftFoot', (0, -.55, -.85))
    p.aim('RightFoot', (0, -.60, -.80))
    top = z + .52 * s
    p.limb('RightArm', 'RightForeArm', (-.055 * s, (-.105 - .012 * hand) * s, top - .035 * s), (-.12 * s, -.10 * s, top - 2))
    p.limb('LeftArm', 'LeftForeArm', (.190 * s, -.020 * s, z - .07 * s), (.42 * s, .16 * s, top - .3))
    p.hand('Right', (-.25, .05, 1), (.3, 1, 0), 34)
    p.hand('Left', (-.10, -.12, -1), (-1, .1, .1), 24)
    return p


def lie_back(who, spread=1, hands='belly', look=0):
    """On the back, one or both hands on the belly or beside the hips. Turned to lie down afterwards."""
    p, s = Pose(who), who['H'] / 1.65
    z = p.bones['Hips'].head_local.z * who['k']
    p.aim('Hips', (0, 0, 1))
    p.aim('Spine1', (0, .02, 1))
    p.aim('Spine2', (0, -.02, 1))
    p.aim('Neck', (.10 * look, -.10, 1))
    p.aim('Head', (.12 * look, .02, 1), look * .8)
    for side, x in (('Left', 1), ('Right', -1)):
        p.limb(side + 'UpLeg', side + 'Leg', (x * .085 * spread * s, -.005 * s, z - .862 * s), (x * .5, -2, z - .3))
        p.aim(side + 'Foot', (x * .45, -1, -.55))
        p.aim(side + 'ToeBase', (x * .40, -1, -.35))
        if hands == 'belly' or hands == side:
            p.limb(side + 'Arm', side + 'ForeArm', (x * .055 * s, -.150 * s, z + (.10 + .05 * x) * s), (x * .6 * s, .10 * s, z + .1 * s))
            p.hand(side, (-x, -.15, -.25), (0, 1, 0), 16)
        else:
            p.limb(side + 'Arm', side + 'ForeArm', (x * .205 * s, -.01 * s, z - .05 * s), (x * .6 * s, .3 * s, z + .1 * s))
            p.hand(side, (-x * .10, -.06, -1), (-x, .3, 0), 22)
    return p


# ---------------------------------------------------------------- cloth
def reach(who, turn=0):
    """Smallest and largest x and y of the skin in the pose of the current frame, seen from above."""
    b, dg = who['body'], bpy.context.evaluated_depsgraph_get()
    if 'skin' not in who:
        who['skin'] = [i for i in range(0, 13380, 3)]
    hide = [m for m in b.modifiers if m.type != 'ARMATURE' and m.show_viewport]
    for m in hide:
        m.show_viewport = False
    dg.update()
    e = b.evaluated_get(dg)
    co = np.empty(len(e.data.vertices) * 3, np.float32)
    e.data.vertices.foreach_get('co', co)
    m4 = np.array(e.matrix_world)
    p = co.reshape(-1, 3)[who['skin']] @ m4[:3, :3].T + m4[:3, 3]
    for m in hide:
        m.show_viewport = True
    return p.min(0), p.max(0)


def apart(a, b, c, d):
    """Distance between two limbs, each a line from one point to another."""
    return min((a.lerp(b, i / 8) - c.lerp(d, j / 8)).length for i in range(9) for j in range(9))


def pressed(p, s):
    """How far limbs run into each other, from their usual thickness."""
    k, at, total = p.k, lambda n: p.at[n].translation, 0
    chest = (at('Spine1') + (at('Spine2') - at('Spine1')) * .4, at('Neck'))
    for side in ('Left', 'Right'):
        arm = [(at(side + 'Arm'), at(side + 'ForeArm'), .045), (at(side + 'ForeArm'), at(side + 'Hand'), .035)]
        for leg in ('Left', 'Right'):
            for a, b, r in arm:
                total += max(0, (r + .062) * s - apart(a, b, at(leg + 'UpLeg').lerp(at(leg + 'Leg'), .3), at(leg + 'Leg')) * k)
                total += max(0, (r + .045) * s - apart(a, b, at(leg + 'Leg'), at(leg + 'Foot')) * k)
        total += max(0, .150 * s - apart(at(side + 'UpLeg').lerp(at(side + 'Leg'), .6), at(side + 'Leg'), *chest) * k)
        total += max(0, .125 * s - apart(*arm[1][:2], *chest) * k)
        total += 2 * max(0, (at(side + 'Hand') * k - p.want[side]).length - .02)       # the hand must get where it belongs
        if getattr(p, 'over', False):                                # an elbow that drops between the knees would drag the cloth down
            e, n = at(side + 'ForeArm') * k, at(side + 'Leg') * k
            total += max(0, min(n.z + .015 * s - e.z, abs(n.x) + .065 * s - abs(e.x))) + max(0, e.z - at(side + 'Arm').z * k + .05 * s)
    a, b = (at(q + 'ForeArm') for q in ('Left', 'Right'))
    return total + max(0, .070 * s - apart(a, at('LeftHand'), b, at('RightHand')) * k)


def bones_over(p, s, room):
    """Rough size of a seated pose from its joints, beyond the place it has."""
    r = {'Arm': .058, 'ForeArm': .045, 'Hand': .045, 'Leg': .062, 'ToeBase': .06, 'Foot': .05}
    q = [(p.at[side + n].translation * p.k, v * s) for side in ('Left', 'Right') for n, v in r.items()]
    q.append((p.at['Hips'].translation * p.k, .125 * s))
    size = [max(c[i] + v for c, v in q) - min(c[i] - v for c, v in q) for i in (0, 1)]
    return max(0, size[0] - room[0]) + max(0, size[1] - room[1])


def fit(who, arms, look, room):
    """Seated pose that stays closest to a rectangle of the simulation: width, depth. Changes the hold of the arms if it has to."""
    found = [one_fit(who, a, look, room) for a in (arms, *(a for a in ('shins', 'knees', 'rest') if a != arms))]
    pick = found[0] if found[0][0] < .21 else min(found, key=lambda f: f[0] + (.03 if f is not found[0] else 0) + .6 * max(0, f[2][0] - room[0] - .04) + .6 * max(0, f[2][1] - room[1] - .04))      # elbows out would sit in a neighbour's place
    print('> fit', pick[3], '%.2f x %.2f for %.2f x %.2f' % (pick[2][0], pick[2][1], *room), [round(f[0], 3) for f in found], flush=True)
    return pick[3], pick[1]


def one_fit(who, arms, look, room):
    best = None
    tries = []
    for hunch in (0, .3, .6):
        for elbow in (.55, .40, .28, .16, .05):
            for feet in (.32, .28, .24):
                for open_ in (.085, .055, .115):
                    for bow in sorted({look.get('bow', .6), .45, .25}):
                        q = dict(look, elbow=elbow, hunch=hunch, feet=feet, open_=open_, bow=bow)
                        p, s = sit(who, arms, **q), who['H'] / 1.65
                        press = pressed(p, s)
                        tries.append((1.6 * press + bones_over(p, s, room) + .03 * abs(bow - look.get('bow', .6)), len(tries), press, q))
    for _, _, press, q in sorted(tries)[:36]:
        sit(who, arms, **q).key(200)
        bpy.context.scene.frame_set(200)
        lo, hi = reach(who)
        over = max(0, hi[0] - lo[0] - room[0]) + max(0, hi[1] - lo[1] - room[1])
        score = over + 1.6 * press + .01 * q['hunch']
        if best is None or score < best[0]:
            best = (score, q, hi - lo, arms)
    return best


def gather(parts, lo, hi, over=.03):
    """Cloth spread on the floor drawn in to the person's own place, at most `over` metres beyond it. The skin does not move."""
    for o in parts:
        if ' Cloth' not in o.name:
            continue
        co = np.empty(len(o.data.vertices) * 3, np.float32)
        o.data.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        for axis in (0, 1):
            for sign, stop in ((-1, -lo[axis]), (1, hi[axis])):
                far = (co[:, axis] * sign - stop).clip(0)
                near = over * (1 - np.exp(-far / over))
                co[:, axis] -= sign * (far - near)
                co[:, 2] += (far - near) * .10                       # the folds rise a little as they close
        o.data.vertices.foreach_set('co', co.ravel())
        o.data.update()
    return parts


def lowest(who, *parts):
    """Lowest skin point of some body parts, in the pose of the current frame."""
    b, dg = who['body'], bpy.context.evaluated_depsgraph_get()
    if 'part' not in who:
        who['part'] = {}
    key = '+'.join(parts)
    if key not in who['part']:
        ids = {g.index for g in b.vertex_groups if any(w in g.name for w in parts)}
        bones = {g.index for g in b.vertex_groups if g.name.startswith(P)}
        who['part'][key] = [v.index for v in b.data.vertices if v.index < 13380 and sum(g.weight for g in v.groups if g.group in ids) > .5 * sum(g.weight for g in v.groups if g.group in bones) > 0]
    hide = [m for m in b.modifiers if m.type != 'ARMATURE' and m.show_viewport]
    for m in hide:
        m.show_viewport = False
    dg.update()
    e = b.evaluated_get(dg)
    z = min((e.matrix_world @ e.data.vertices[i].co).z for i in who['part'][key])
    for m in hide:
        m.show_viewport = True
    return z


def wrap(who, top, bottom, mat, full=1.4, hem=.29, grid=.016, gap=0, pad=.012, knees=False, back=0, ease=0):
    """Cloth wound round the standing body from one height to another (parts of body height), with room for folds."""
    b, rig, k, H = who['body'], who['rig'], who['k'], who['H']
    pts = np.array([v.co for v in b.data.vertices][:13380]) * k
    bones = {g.index for g in b.vertex_groups if g.name.startswith(P)}
    hands = {i for i in bones if any(w in b.vertex_groups[i].name for w in ('Arm', 'Hand'))}
    keep = np.array([sum(g.weight for g in v.groups if g.group in hands) < .3 * sum(g.weight for g in v.groups if g.group in bones) for v in b.data.vertices[:13380]])
    pts = pts[keep]
    n = 176
    ang = np.linspace(0, math.tau, n, endpoint=False)
    rows = int((top - bottom) * H / grid)
    rng = np.random.default_rng(who['rng'].randrange(9999))
    phase, v, uv = rng.uniform(0, 6.28, 5), [], []
    last = None
    for r in range(rows + 1):
        z = H * (top - (top - bottom) * r / rows)
        near = next(q for q in (pts[abs(pts[:, 2] - z) < w] for w in (.022, .035, .05, .08, .3)) if len(q) > 2)
        c = np.array([0, near[:, 1].mean()]) if r < 3 else c * .9 + np.array([0, near[:, 1].mean()]) * .1
        q = near[:, :2] - c
        rad = np.array([(q @ np.array([math.cos(a), math.sin(a)])).max() for a in ang]) + pad + ease * min(1, max(0, r * grid - .08) / .07)       # support line: taut round the body
        rad = np.maximum(rad, .05)
        if last is not None:
            rad = np.maximum(rad, last * .995)
        last = rad
        fold = (full - 1) * min(1, r / 14)
        out = np.where(np.sin(ang) < -.35, min(hem, .17), hem) if knees else hem       # close to the shins, so that the arms go round it
        rad = rad + (out - rad).clip(0) * (r / rows) ** .8 * min(1, r / 6)
        wave = sum(np.sin(ang * m + f) * w for m, f, w in zip((13, 19, 29, 37, 8), phase, (.35, .3, .2, .1, .4)))
        rr = rad * (1 + .34 * fold * (wave * .5 + .5))
        for a, q in zip(ang, rr):
            up = z + back * H * max(0, math.sin(a) * .7 + .3) * r / rows     # shorter behind, where the person sits on it
            v.append((math.cos(a) * q + c[0], math.sin(a) * q + c[1], up))
            uv.append((a / math.tau * n * grid * .62, up))
    f = [(r * n + i, (r + 1) * n + i, (r + 1) * n + (i + 1) % n, r * n + (i + 1) % n) for r in range(rows) for i in range(n) if abs((i + .5) / n * 360 - 270) >= gap]
    me = bpy.data.meshes.new('Cloth')
    me.from_pydata([(x / k, y / k, z / k) for x, y, z in v], [], f)
    u = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for li in p.loop_indices:
            i = me.loops[li].vertex_index
            x = uv[i][0] + (n * grid * .62 if i % n == 0 and p.vertices[3] == i else 0)
            u.data[li].uv = (x, uv[i][1])
    me.materials.append(mat)
    me.shade_smooth()
    o = bpy.data.objects.new('Cloth', me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = rig
    faces = [p.vertices for p in b.data.polygons if max(p.vertices) < 13380 and all(keep[i] for i in p.vertices)]
    tree = BVHTree.FromPolygons([w.co for w in b.data.vertices], faces)
    names = {g.index: g.name for g in b.vertex_groups if g.name.startswith(P)}
    for i, w in enumerate(me.vertices):                              # follows the nearest skin
        hit, _, face, _ = tree.find_nearest(w.co)
        total = {}
        for j in faces[face]:
            for g in b.data.vertices[j].groups:
                if g.group in names and 'Arm' not in names[g.group] and 'Hand' not in names[g.group]:
                    total[names[g.group]] = total.get(names[g.group], 0) + g.weight
        s = sum(total.values()) or 1
        for name, g in total.items():
            (o.vertex_groups.get(name) or o.vertex_groups.new(name=name)).add([i], g / s, 'REPLACE')
    pin = o.vertex_groups.new(name='pin')
    for r, g in ((0, 1), (1, 1), (2, .5)):
        pin.add(list(range(r * n, r * n + n)), g, 'REPLACE')
    if knees:                                                        # drawn over the knees and kept there, as a seated person does
        at = [rig.data.bones[P + side + 'Leg'].head_local * k for side in ('Left', 'Right')]
        for i, (x, y, z) in enumerate(v):
            if i >= 3 * n and z > at[0].z - .02 and at[0].y - .02 <= y < at[0].y + .13 and abs(x) > abs(at[0].x):
                pin.add([i], .55, 'REPLACE')                         # along the outside of the thighs
            if i < 3 * n or y >= at[0].y:
                continue
            if z > at[0].z - .05:                                    # on each knee firmly; free between them
                far = min(math.hypot(x - q.x, max(0, z - q.z)) for q in at) / .11
                hold = .92
            else:                                                    # down the shins loosely
                far, hold = max(0, abs(x) - abs(at[0].x)) / .10, .45
            if far < 1:
                pin.add([i], hold * (1 - far) ** .5, 'REPLACE')
    o.modifiers.new('Armature', 'ARMATURE').object = rig
    return o


def drape(who, garments, frames, stiff=1):
    """Run the cloth over the body while it moves into its pose, then let it rest."""
    sc = bpy.context.scene
    b = who['body']
    c = b.modifiers.new('Collision', 'COLLISION')
    b.collision.thickness_outer, b.collision.cloth_friction, b.collision.damping = .004, 12, .6
    near = bpy.data.collections.new('Skin and floor')
    for o in [b, *(o for o in sc.objects if o.name.startswith('Floor'))]:
        near.objects.link(o)
    for o in garments:
        if o.get('still'):
            continue
        m = o.modifiers.new('Cloth', 'CLOTH')
        s = m.settings
        s.quality, s.mass = 12, .22
        s.tension_stiffness = s.compression_stiffness = 18 * stiff
        s.shear_stiffness, s.bending_stiffness = 6 * stiff, .35 * stiff
        s.air_damping = 1.5
        s.vertex_group_mass, s.pin_stiffness = 'pin', 1
        s.shrink_min = -o.get('slack', 0)
        q = m.collision_settings
        q.collision_quality, q.distance_min, q.use_self_collision, q.self_distance_min, q.self_friction = 4, o.get('away', .004), True, .0035, 8
        q.collection = None if o.get('over') else near               # only the coat skirt feels the waistcoat
        m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    for f in range(1, frames + 1):
        sc.frame_set(f)
        if f % 20 == 0:
            print('> cloth', f, 'of', frames, time.strftime('%H:%M:%S'), flush=True)


def covered(who, g):
    """Share of the skin of the thighs that lies under the cloth. A knee that has slipped through shows here."""
    b, dg = who['body'], bpy.context.evaluated_depsgraph_get()
    legs = {v.index for v in b.vertex_groups if v.name.endswith('UpLeg')}
    want = [v.index for v in b.data.vertices[:13380] if sum(q.weight for q in v.groups if q.group in legs) > .6][::4]
    c, s = g.evaluated_get(dg), b.evaluated_get(dg)
    tree = BVHTree.FromPolygons([c.matrix_world @ v.co for v in c.data.vertices], [p.vertices for p in c.data.polygons])
    turn, hit = s.matrix_world.to_3x3(), 0
    for i in want:
        v = s.data.vertices[i]
        hit += tree.ray_cast(s.matrix_world @ v.co - turn @ v.normal * .004, (turn @ v.normal).normalized(), .30)[0] is not None
    return hit / len(want)


def tufts(who, count=15000, size=.0017):
    """Very short coiled hair: thousands of small knots standing on the scalp."""
    b, dg = who['body'], bpy.context.evaluated_depsgraph_get()
    e = b.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=dg)
    me.transform(b.matrix_world)
    w = np.empty(len(me.vertices), np.float32)
    me.attributes['crown'].data.foreach_get('value', w)
    rng = np.random.default_rng(who['rng'].randrange(9999))
    me.calc_loop_triangles()
    tri = np.array([t.vertices for t in me.loop_triangles])
    tri = tri[w[tri].min(1) > .35]
    co = np.array([v.co for v in me.vertices])
    a, c, d = co[tri[:, 0]], co[tri[:, 1]], co[tri[:, 2]]
    n = np.cross(c - a, d - a)
    area = np.linalg.norm(n, axis=1)
    pick = rng.choice(len(tri), count, p=area / area.sum())
    u, v = rng.random(count), rng.random(count)
    flip = u + v > 1
    u[flip], v[flip] = 1 - u[flip], 1 - v[flip]
    at = a[pick] + (c - a)[pick] * u[:, None] + (d - a)[pick] * v[:, None]
    share = w[tri[pick]].mean(1)
    keep = rng.random(count) < np.clip((share - .45) / .35, 0, 1)      # thin out towards the hairline
    at, nn = at[keep], (n / np.maximum(area, 1e-12)[:, None])[pick][keep]
    bpy.data.meshes.remove(me)
    side = np.cross(nn, rng.normal(size=nn.shape))
    side /= np.linalg.norm(side, axis=1)[:, None]
    third = np.cross(nn, side)
    r = size * rng.uniform(.6, 1.35, len(at))[:, None]
    lean = nn + .7 * side * rng.uniform(-1, 1, len(at))[:, None]
    ring = [side * r, (-.5 * side + .87 * third) * r, (-.5 * side - .87 * third) * r]
    pts = [at + q for q in ring] + [at + q * 1.1 + lean * r * 1.2 for q in ring] + [at + lean * r * 2.1]
    m = len(at)
    V = np.stack(pts, 1).reshape(-1, 3)
    base = np.arange(m)[:, None] * 7
    F = np.concatenate([base + np.array(q) for q in ((0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4), (2, 0, 3), (2, 3, 5), (3, 4, 6), (4, 5, 6), (5, 3, 6))])
    o = bpy.data.meshes.new('Hair')
    o.from_pydata(V.tolist(), [], F.tolist())
    mat = bpy.data.materials.get('Hair') or bpy.data.materials.new('Hair')
    mat.use_nodes = True
    p = next(q for q in mat.node_tree.nodes if q.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value, p.inputs['Roughness'].default_value = (.012, .009, .008, 1), .8
    p.inputs['Specular IOR Level'].default_value = .12
    o.materials.append(mat)
    q = bpy.data.objects.new('Hair', o)
    bpy.context.scene.collection.objects.link(q)
    return q


def movable(o):
    """Remember for each point how far it goes with the head and with the breath, for the film."""
    names = {g.index: g.name.replace(P, '') for g in o.vertex_groups if g.name.startswith(P)}
    part = {'turn': {'Head': 1, 'HeadTop_End': 1, 'Neck': .45}, 'breath': {'Spine2': 1, 'Spine1': .8, 'Spine': .35, 'LeftShoulder': .5, 'RightShoulder': .5}}
    for key, share in part.items():
        w = np.zeros(len(o.data.vertices), np.float32)
        for v in o.data.vertices:
            all_ = [(names[g.group], g.weight) for g in v.groups if g.group in names]
            w[v.index] = sum(share.get(n, 0) * g for n, g in all_) / (sum(g for _, g in all_) or 1)
        o.data.attributes.new(key, 'FLOAT', 'POINT').data.foreach_set('value', w)


def freeze(who, garments, name):
    """Still copies of everything, in metres."""
    for o in [who['body'], who['eyes'], *who['extra'], *garments]:
        movable(o)
    dg = bpy.context.evaluated_depsgraph_get()
    out = [] if who['extra'] else [tufts(who)]
    for o in [who['body'], who['eyes'], *who['extra'], *garments]:
        if o in garments and not o.get('solid'):
            t = o.modifiers.new('Thick', 'SOLIDIFY')
            t.thickness, t.offset = o.get('thick', .0028) / who['k'], 1
            u = o.modifiers.new('Round', 'SUBSURF')
            u.levels = u.render_levels = 1
        dg.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        me.transform(o.matrix_world)
        me.shade_smooth()
        q = bpy.data.objects.new(f'{name} {o.name.split(".")[-1]}', me)
        bpy.context.scene.collection.objects.link(q)
        out.append(q)
    for o in [*garments, *who['extra'], who['eyes'], who['body'], who['rig']]:
        bpy.data.objects.remove(o)
    return out


def shell(who, choose, offset, mat, relax=2, sim=None, slack=.05, keep=.8, name='Cloth'):
    """A garment cut from the body's own surface: moved outwards, smoothed, and if asked loosened into folds.
    choose(point in metres, share of arm bones) says which part of the standing body it covers. sim: hold of the seams."""
    b, rig, k = who['body'], who['rig'], who['k']
    bones = {g.index: g.name for g in b.vertex_groups if g.name.startswith(P)}
    n = 13380
    co = np.array([v.co for v in b.data.vertices[:n]])
    no = np.array([v.normal for v in b.data.vertices[:n]])
    arm = np.zeros(n)
    for v in b.data.vertices[:n]:
        t = sum(g.weight for g in v.groups if g.group in bones) or 1
        arm[v.index] = sum(g.weight for g in v.groups if g.group in bones and ('Arm' in bones[g.group] or 'Hand' in bones[g.group])) / t
    ends = np.array([p.vertices[i] for p in b.data.polygons if max(p.vertices) < n for i in (0, 1, 1, 2, 2, 3, 3, 0)]).reshape(-1, 2)
    for _ in range(12):                                               # broad directions, without the small forms of the skin
        total = no * .5
        np.add.at(total, ends[:, 0], no[ends[:, 1]])
        no = total / np.linalg.norm(total, axis=1)[:, None]
    ok = np.array([choose(c * k, a) for c, a in zip(co, arm)])
    faces = [tuple(p.vertices) for p in b.data.polygons if max(p.vertices) < n and all(ok[i] for i in p.vertices)]
    used = sorted({i for f in faces for i in f})
    new = {i: j for j, i in enumerate(used)}
    pos = (co + no * (offset / k))[used]
    F = [tuple(new[i] for i in f) for f in faces]
    count = {}
    for f in F:
        for i, j in zip(f, f[1:] + f[:1]):
            e = (min(i, j), max(i, j))
            count[e] = count.get(e, 0) + 1
    E = np.array(list(count))
    rim = np.zeros(len(used), bool)
    for e, c in count.items():
        if c == 1:
            rim[list(e)] = True
    R = np.array([e for e, c in count.items() if c == 1])
    for _ in range(14):                                               # straight seams
        total, deg = np.zeros_like(pos), np.zeros(len(pos))
        for i, j in ((0, 1), (1, 0)):
            np.add.at(total, R[:, i], pos[R[:, j]])
            np.add.at(deg, R[:, i], 1)
        pos = np.where((deg > 0)[:, None], .4 * pos + .6 * total / np.maximum(deg, 1)[:, None], pos)
    for _ in range(relax):
        total, deg = np.zeros_like(pos), np.zeros(len(pos))
        np.add.at(total, E[:, 0], pos[E[:, 1]])
        np.add.at(total, E[:, 1], pos[E[:, 0]])
        np.add.at(deg, E.ravel(), 1)
        near = total / deg[:, None]
        pos = np.where(rim[:, None], pos, .4 * pos + .6 * near)
        back = ((pos - co[used]) * no[used]).sum(1)                   # never through the skin
        pos += no[used] * np.maximum(keep * offset / k - back, 0)[:, None]
    chest = {b.vertex_groups[q].index for q in ('nipple', 'nippleTip')}
    small = np.array([any(g.group in chest and g.weight > 0 for g in b.data.vertices[i].groups) for i in used])
    for _ in range(4):
        grown = small.copy()
        grown[E[small[E[:, 0]], 1]] = grown[E[small[E[:, 1]], 0]] = True
        small = grown
    for _ in range(60 if small.any() else 0):                         # a garment lies flat over the chest
        total, deg = np.zeros_like(pos), np.zeros(len(pos))
        far = 1 / np.maximum(np.linalg.norm(pos[E[:, 0]] - pos[E[:, 1]], axis=1), 1e-5)
        for i, j in ((0, 1), (1, 0)):
            np.add.at(total, E[:, i], pos[E[:, j]] * far[:, None])
            np.add.at(deg, E[:, i], far)
        pos = np.where((small & ~rim)[:, None], total / deg[:, None], pos)
    me = bpy.data.meshes.new(name)
    me.from_pydata(pos.tolist(), [], F)
    u = me.uv_layers.new(name='UVMap')
    for li, l in enumerate(me.loops):
        p = pos[l.vertex_index] * k
        u.data[li].uv = (p[0] + .6 * p[1], p[2])
    me.materials.append(mat)
    me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = rig
    for j, i in enumerate(used):
        for g in b.data.vertices[i].groups:
            if g.group in bones:
                (o.vertex_groups.get(bones[g.group]) or o.vertex_groups.new(name=bones[g.group])).add([j], g.weight, 'REPLACE')
    if sim is not None:
        pin = o.vertex_groups.new(name='pin')
        for j in range(len(used)):
            pin.add([j], 1.0 if rim[j] else sim, 'REPLACE')
        o['slack'] = slack
    if small.any():                                                   # the very small faces of the chest would pucker: plain cloth instead
        import bmesh
        m = bmesh.new()
        m.from_mesh(me)
        m.verts.ensure_lookup_table()
        bmesh.ops.dissolve_verts(m, verts=[m.verts[int(j)] for j in np.flatnonzero(small & ~rim)])
        big = [f for f in m.faces if len(f.verts) > 5]
        done = bmesh.ops.poke(m, faces=big)
        cut = {e for f in done['faces'] for e in f.edges if any(v in done['verts'] for v in e.verts)}
        bmesh.ops.subdivide_edges(m, edges=list(cut), cuts=2, use_grid_fill=True)
        m.to_mesh(me)
        m.free()
        me.shade_smooth()
    o['still'] = sim is None
    o.modifiers.new('Armature', 'ARMATURE').object = rig
    return o


def floor(z=0):
    me = bpy.data.meshes.new('Floor')
    me.from_pydata([(-3, -3, z), (3, -3, z), (3, 3, z), (-3, 3, z)], [], [(0, 1, 2, 3)])
    o = bpy.data.objects.new('Floor', me)
    bpy.context.scene.collection.objects.link(o)
    o.modifiers.new('Collision', 'COLLISION')
    o.collision.thickness_outer, o.collision.cloth_friction = .003, 20
    return o


UNDYED, INDIGO, BROWN, OCHRE = (.42, .35, .25), (.035, .05, .10), (.13, .075, .042), (.30, .19, .09)


def worn(name, dark, light, rough, scale=30, metal=0, bump=.4):
    """Felt, leather or metal with use on it."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    p = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    rest = node(t, 'TexCoord')
    big, fine = node(t, 'TexNoise', Scale=scale, Detail=6), node(t, 'TexNoise', Scale=scale * 14, Detail=2)
    for n in (big, fine):
        t.links.new(rest.outputs['Object'], n.inputs['Vector'])
    ramp = node(t, 'ValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = .36, .66
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*dark, 1), (*light, 1)
    t.links.new(big.outputs['Fac'], ramp.inputs['Fac'])
    t.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
    b = node(t, 'Bump', Strength=bump, Distance=.0008)
    t.links.new(fine.outputs['Fac'], b.inputs['Height'])
    t.links.new(b.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Roughness'].default_value, p.inputs['Metallic'].default_value = rough, metal
    p.inputs['Specular IOR Level'].default_value = .3
    return m


def rigid(who, name, verts, faces, mat, bone, smooth=True):
    """A hard piece that goes with one bone. Metres, on the standing body."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(c / who['k'] for c in v) for v in verts], [], faces)
    me.materials.append(mat)
    if smooth:
        me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = who['rig']
    o.vertex_groups.new(name=P + bone).add(list(range(len(verts))), 1, 'REPLACE')
    o.modifiers.new('Armature', 'ARMATURE').object = who['rig']
    o['still'], o['solid'] = True, True
    return o


def shoe(who, side, mat):
    """Low leather shoe over one foot, with a sole."""
    b, k, H = who['body'], who['k'], who['H']
    ids = {g.index for g in b.vertex_groups if g.name in (P + side + 'Foot', P + side + 'ToeBase')}
    low = np.array([v.co for v in b.data.vertices[:13380] if any(g.group in ids and g.weight > .1 for g in v.groups)]) * k
    ang, n = np.linspace(0, math.tau, 72, endpoint=False), 72
    d = np.stack([np.cos(ang), np.sin(ang)], 1)
    fan = np.cos(ang[:, None] - ang[None, :])
    rows = []
    for z, pad in ((-.007, .001), (-.007, .007), (.003, .008), (.004, .004), (.014, .005), (.024, .005), (.034, .005), (.044, .005), (.055, .005), (.068, .005), (.082, .006)):
        near = low[abs(low[:, 2] - max(z, .012)) < .009][:, :2]
        c = (near.min(0) + near.max(0)) / 2
        h = ((near - c) @ d.T).max(0) + pad
        r = np.where(fan > .02, h[None, :] / np.maximum(fan, .02), 9).min(1)      # outline of the foot at this height, drawn taut
        rows.append(np.column_stack([c + d * r[:, None], np.full(n, z)]))
    for i in range(5, len(rows) - 1):                                # even out the instep
        rows[i][:, :2] = .5 * rows[i][:, :2] + .25 * (rows[i - 1][:, :2] + rows[i + 1][:, :2])
    v = [tuple(q) for r in rows for q in r]
    f = [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(len(rows) - 1) for i in range(n)] + [tuple(range(n))[::-1]]
    o = rigid(who, 'Shoe', v, f, mat, side + 'Foot')
    o['solid'] = False
    return o


def hat(who, mat, brim=.104, turn=0):
    """Felt hat with the brim turned up on three sides, a corner to the front."""
    b, k = who['body'], who['k']
    g = b.vertex_groups['scalp'].index
    top = np.array([v.co for v in b.data.vertices[:13380] if any(x.group == g and x.weight > .5 for x in v.groups)]) * k
    lo, hi = top.min(0), top.max(0)
    hi[2] -= .022                                                     # sits down on the brow
    cx, cy, rx, ry = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (hi[0] - lo[0]) / 2 + .012, (hi[1] - lo[1]) / 2 + .012
    z0, n, rows = hi[2] - .068, 96, []
    for u in (0, .25, .5, .72, .88, .97, 1):                          # crown, from the top down
        rows.append([(cx + rx * .93 * math.sin(u * 1.57) ** .75 * math.cos(a), cy + ry * .93 * math.sin(u * 1.57) ** .75 * math.sin(a), z0 + .092 * math.cos(u * 1.57) ** .55 if u < 1 else z0) for a in np.linspace(0, math.tau, n, endpoint=False)])
    for u in np.linspace(.08, 1, 12):
        ring = []
        for a in np.linspace(0, math.tau, n, endpoint=False):
            up = (.5 - .5 * math.cos(3 * (a + turn + math.pi / 2))) ** .8
            wide, bend = brim * u, up * u ** .7
            out = wide * (1 - 1.02 * bend) + .006 - .026 * bend * u                    # turned up flat against the crown
            ring.append((cx + (rx + out) * math.cos(a), cy + (ry + out) * math.sin(a), z0 + wide * (.12 + .74 * bend) + .003 * math.sin(5 * a + 1)))
        rows.append(ring)
    v = [q for r in rows for q in r]
    f = [(r * n + i, (r + 1) * n + i, (r + 1) * n + (i + 1) % n, r * n + (i + 1) % n) for r in range(len(rows) - 1) for i in range(n)]
    for h in who['extra']:                                            # hair inside the crown is pressed flat: leave it out
        import bmesh
        m = bmesh.new()
        m.from_mesh(h.data)
        bmesh.ops.delete(m, geom=[w for w in m.verts if w.co.z * k > z0 + .004], context='VERTS')
        m.to_mesh(h.data)
        m.free()
    o = rigid(who, 'Hat', v, f, mat, 'Head')
    o['solid'] = False
    return o


def book(leather, paper):
    """An open ledger, its spine along y and its pages up. Metres."""
    def slab(name, half, deep, z0, z1, mat, curve):
        xs = np.linspace(-half, half, 25)
        top = [z1 + curve * math.sin(min(1, abs(x) / half) * math.pi) ** .7 - .006 * math.exp(-(x / .006) ** 2) * (curve > 0) for x in xs]
        v = [(x, y, z0) for x in xs for y in (-deep, deep)] + [(x, y, t) for x, t in zip(xs, top) for y in (-deep, deep)]
        n, f = 50, []
        for i in range(24):
            a = 2 * i
            f += [(a, a + 1, a + 3, a + 2), (n + a, n + a + 2, n + a + 3, n + a + 1), (a, a + 2, n + a + 2, n + a), (a + 1, n + a + 1, n + a + 3, a + 3)]
        f += [(0, n, n + 1, 1), (48, 49, n + 49, n + 48)]
        me = bpy.data.meshes.new(name)
        me.from_pydata(v, [], f)
        me.materials.append(mat)
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        return o
    return [slab('Ledger cover', .152, .118, -.004, 0, leather, 0), slab('Ledger pages', .146, .112, .0004, .010, paper, .007)]


def gun_tool(kind):
    """What a gunner holds: a pole with a sponge and a rammer, a linstock with its slow match, a leather bucket. Shapes after common gunner's tools (I)."""
    ash, hide, rope = worn('Stick', (.09, .055, .030), (.17, .115, .065), .7, 14), worn('Leather', (.030, .017, .010), (.075, .042, .022), .55, 20), worn('Rope', (.22, .165, .09), (.38, .29, .17), .95, 60)
    iron, wool_ = worn('Musket steel', (.05, .048, .045), (.14, .13, .12), .5, 40, 1), worn('Shirt', (.30, .27, .21), (.48, .43, .34), .98, 90, bump=.9)
    if kind == 'pole':                                                # 2.3 m long, sponge at one end
        rows = [('Pole', ash, [(0, .019), (2.3, .019)]), ('Sponge', wool_, [(2.02, .020), (2.03, .046), (2.28, .048), (2.31, .040), (2.32, .004)]), ('Rammer', ash, [(-.02, .004), (-.02, .046), (.10, .046), (.115, .021)])]
    elif kind == 'linstock':
        rows = [('Staff', ash, [(0, .008), (.05, .014), (1.05, .016), (1.10, .017)]), ('Ferrule', iron, [(1.08, .019), (1.16, .019), (1.18, .009), (1.27, .008), (1.28, .002)]), ('Match', rope, [(.86, .018), (.87, .028), (1.02, .028), (1.03, .018)])]
    else:                                                             # hangs down from the hand
        rows = [('Bucket', hide, [(-.36, .004), (-.36, .105), (-.355, .110), (-.10, .135), (-.095, .138), (-.085, .135), (-.085, .126), (-.34, .100), (-.345, .004)])]
    out = []
    for name, mat, row in rows:
        v = [(x, r * math.cos(a), r * math.sin(a)) for x, r in row for a in np.linspace(0, math.tau, 24, endpoint=False)]
        f = [(24 * i + j, 24 * i + (j + 1) % 24, 24 * (i + 1) + (j + 1) % 24, 24 * (i + 1) + j) for i in range(len(row) - 1) for j in range(24)]
        out.append((name, mat, v, f))
    if kind == 'bucket':
        out = [(n, m, [(y, z, x) for x, y, z in v], f) for n, m, v, f in out]
        arc = [(.128 * math.cos(a), 0, -.10 + .115 * math.sin(a)) for a in np.linspace(0, math.pi, 17)]
        v = [(x + .006 * math.cos(b) * x / .128, .006 * math.sin(b), z + .006 * math.cos(b)) for x, _, z in arc for b in np.linspace(0, math.tau, 8, endpoint=False)]
        out.append(('Bucket handle', hide, v, [(8 * i + j, 8 * i + (j + 1) % 8, 8 * (i + 1) + (j + 1) % 8, 8 * (i + 1) + j) for i in range(16) for j in range(8)]))
    parts = []
    for name, mat, v, f in out:
        me = bpy.data.meshes.new(name)
        me.from_pydata(v, [], f)
        me.materials.append(mat)
        me.shade_smooth()
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        parts.append(o)
    return parts


def cane(wood, brass, tall):
    """A walking cane along x with a brass knob."""
    parts = []
    for name, mat, rows in (('Cane', wood, [(0, .007), (.03, .008), (.5, .010), (tall - .03, .0125), (tall - .02, .0125)]),
                            ('Knob', brass, [(tall - .034, .0135), (tall - .022, .0145), (tall - .018, .012), (tall - .008, .019), (tall + .006, .021), (tall + .018, .016), (tall + .024, .005)])):
        v = [(x, r * math.cos(a), r * math.sin(a)) for x, r in rows for a in np.linspace(0, math.tau, 24, endpoint=False)]
        f = [(24 * i + j, 24 * i + (j + 1) % 24, 24 * (i + 1) + (j + 1) % 24, 24 * (i + 1) + j) for i in range(len(rows) - 1) for j in range(24)] + [tuple(range(24))[::-1], tuple(range(24 * (len(rows) - 1), 24 * len(rows)))]
        me = bpy.data.meshes.new(name)
        me.from_pydata(v, [], f)
        me.materials.append(mat)
        me.shade_smooth()
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        parts.append(o)
    return parts


# The garrison and the Company's men in the film. All are imagined.
STAFF = {
    'Outer sentry': dict(seed=43, height=1.70),
    'Court sentry': dict(seed=52, height=1.66, wool=(.050, .058, .066), hair='short04', body=dict(age=.72, weight=.60, muscle=.45, tone=.56), look=-.35, stance=(.095, .02, -.12, -.06), hat=dict(brim=.110, turn=.12)),
    'Stair sentry': dict(seed=61, height=1.76, wool=(.072, .080, .090), hair='short02', body=dict(age=.42, weight=.34, muscle=.50, tone=.64), look=.15, stance=(.10, -.06, -.14, .01), hat=dict(brim=.098, turn=-.10)),
    'Clerk': dict(seed=71, height=1.68, wool=(.115, .098, .070), hair='short01', tool='book', body=dict(age=.45, weight=.32, muscle=.38, tone=.64), look=.1, nod=.5, stance=(.075, .02, -.095, -.05), hat=None),
    'Company agent': dict(seed=82, height=1.73, wool=(.085, .045, .030), hair='short02', tool='cane', body=dict(age=.75, weight=.52, muscle=.45, tone=.60), look=-.3, stance=(.085, .015, -.13, -.09), hat=dict(brim=.100)),
    # for the scene of the 1770s (people.py); work at a gun and marching are imagined
    'Patrol 1': dict(seed=91, height=1.71, tool='shoulder', body=dict(age=.55, weight=.42, tone=.60), look=0, hat=dict(brim=.104)),
    'Patrol 2': dict(seed=92, height=1.68, wool=(.050, .058, .066), tool='shoulder', body=dict(age=.45, weight=.36, tone=.74, race='african', wet=.6), look=.1, hat=dict(brim=.100, turn=.08)),
    'Post': dict(seed=93, height=1.70, wool=(.056, .066, .080), body=dict(age=.50, weight=.40, tone=.78, race='african', wet=.6), look=-.3, hat=dict(brim=.102, turn=-.06)),
    'Rammer': dict(seed=94, height=1.67, tool='pole', coat=False, body=dict(age=.50, weight=.42, muscle=.60, tone=.76, race='african', wet=.6), look=.35, nod=.3, stance=(.14, -.05, -.15, .06), hat=None),
    'Bucket': dict(seed=95, height=1.65, tool='bucket', coat=False, body=dict(age=.62, weight=.44, muscle=.55, tone=.60), look=.5, stance=(.095, -.03, -.11, .03), hat=dict(brim=.098)),
    'Gunner': dict(seed=96, height=1.72, wool=(.072, .080, .090), tool='linstock', hair='short04', body=dict(age=.72, weight=.52, tone=.58), look=-.2, stance=(.10, .0, -.13, -.07), hat=dict(brim=.106, turn=.1))}


def soldier(seed=43, height=1.70, name='Soldier', wool=(.060, .072, .088), hair='short02', tool='musket', body={}, look=.45, nod=0, stance=(.085, .015, -.15, -.105), hat=dict(), coat=True):
    """A guard at rest: coat over waistcoat, breeches, stockings, hat, his musket standing on the ground. Dress estimated from
    Dutch pictures of about 1750-1790 (reviews and elmina/SOURCES.md); no record of Elmina's own issue was found."""
    import os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import musket as arms
    sc = bpy.context.scene
    who = person(seed, 'm', height, **{**dict(age=.60, weight=.45, muscle=.52, tone=.60, wet=.45, race='caucasian', hair=hair, eyes_shut=.12), **body})
    H, k, s = height, who['k'], height / 1.65
    gun, lean = Vector((-.315 * s, -.13 * s, 0)), Vector((.035, .02, 1)).normalized()
    hold = gun + lean * ((.90 if tool == 'cane' else 1.00) * s)
    march = tool == 'shoulder'
    if march:                                                        # a step, the musket on the left shoulder
        stance = (.075, -.27, -.075, .30)
        gun = Vector((.235, -.250, .86)) * s
        lean = (Vector((.175, .035, 1.475)) * s - gun).normalized()
    bore = Vector((0, -.36, .99)) * s                                 # the pole of the gunner, level across the body
    page = Vector((.0, -.335, 1.085)) * s                             # middle of an open ledger

    def pose(down, hands=True):
        p = Pose(who)
        p.root = Vector((0 if march else .035 * s, 0, -(.055 if march else .022) * s - down[0])) / k
        p.aim('Hips', (-.06, .03, 1))
        p.aim('Spine', (.0, .02, 1))
        p.aim('Spine1', (.05, .10, 1))
        p.aim('Spine2', (.05, -.26, 1))
        p.aim('Neck', (.0, -.42 - .3 * nod, 1), look * .55)
        p.aim('Head', (.02, -.16 - 1.0 * nod, 1), look)
        for side, x, foot, z in (('Left', 1, stance[:2], down[1]), ('Right', -1, stance[2:], down[2])):
            p.limb(side + 'UpLeg', side + 'Leg', (foot[0] * s, foot[1] * s, .085 * s - z), (x * .25, -3, .6))
            out = .12 if march else .22 if x > 0 else .42
            p.aim(side + 'Foot', (x * out, -1, -1.15 if march and x < 0 else -.36))
            p.aim(side + 'ToeBase', (x * out, -1, -.03))
        if hands and tool == 'book':
            p.limb('LeftArm', 'LeftForeArm', page + Vector((.105, .085, -.045)) * s, (.55 * s, .5 * s, .6 * s))
            p.hand('Left', (-.55, -.85, .10), (.1, .2, 1), 16)
            p.limb('RightArm', 'RightForeArm', page + Vector((-.145, .055, .060)) * s, (-.6 * s, .45 * s, .7 * s))
            p.hand('Right', (.75, -.62, -.12), (0, -.15, -1), 18)
        elif hands and tool == 'cane':
            p.limb('RightArm', 'RightForeArm', hold + Vector((-.012, .070, .050)) * s, (-1.2 * s, .9 * s, 1.0 * s))
            p.hand('Right', (.05, -1, -.42), (.15, .1, -1), 34)
            p.limb('LeftArm', 'LeftForeArm', (.335 * s, -.055 * s, .80 * s), (.5 * s, 1.0 * s, 1.0 * s))
            p.hand('Left', (.03, -.14, -1), (-1, .25, 0), 24)
        elif hands and march:
            p.limb('LeftArm', 'LeftForeArm', gun + Vector((.035, .045, -.045)) * s, (.9 * s, .8 * s, .9 * s))
            p.hand('Left', (-.10, -1, .12), (-.35, 0, 1), 52)
            p.limb('RightArm', 'RightForeArm', (-.31 * s, -.17 * s, .82 * s), (-.5 * s, 1.0 * s, 1.0 * s))
            p.hand('Right', (-.03, -.42, -1), (1, .2, 0), 34)
        elif hands and tool == 'pole':
            for side, x in (('Left', 1), ('Right', -1)):
                p.limb(side + 'Arm', side + 'ForeArm', bore + Vector((x * .25, .085, .012 if x > 0 else -.040)) * s, (x * .8 * s, .8 * s, .8 * s))
                p.hand(side, (-x * .15, -1, -.05 * x), (0, 0, -1 if x > 0 else 1), 66)
        elif hands and tool == 'bucket':
            for side, x in (('Left', 1), ('Right', -1)):
                p.limb(side + 'Arm', side + 'ForeArm', (x * (.33 if x > 0 else .30) * s, -.05 * s, (.80 if x > 0 else .775) * s), (x * .5 * s, 1.0 * s, 1.0 * s))
                p.hand(side, (x * .03, -.12, -1), (-x, .25, 0), 22 if x > 0 else 70)
        elif hands:
            p.limb('RightArm', 'RightForeArm', hold + Vector((-.040, .085, .028)) * s, (-1.2 * s, .9 * s, 1.0 * s))
            p.hand('Right', (.06, -1, -.22), (1, 0, 0), 66)
            p.limb('LeftArm', 'LeftForeArm', (.365 * s, -.075 * s, .80 * s), (.5 * s, 1.0 * s, 1.0 * s))
            p.hand('Left', (.03, -.18, -1), (-1, .25, 0), 20)
        return p

    down = [0, 0, 0]
    for _ in range(3):
        pose(down).key(40)
        sc.frame_set(40)
        for i, side in enumerate(('Left', 'Right')):
            down[i + 1] += lowest(who, side + 'Foot', side + 'Toe') - .008   # the soles
    sc.frame_set(1)
    Pose(who).key(1)
    sc.frame_set(1)
    bone = {b.name.replace(P, ''): b for b in who['rig'].data.bones}
    wrist, elbow, neck = (bone[n].head_local * k for n in ('LeftHand', 'LeftForeArm', 'Neck'))
    along = (Vector(elbow) - Vector(wrist)).normalized()
    reach = lambda c: (Vector((abs(c[0]), c[1], c[2])) - Vector(wrist)).dot(along)       # how far up the arm from the wrist
    linen, wool = cloth('Shirt', (.52, .47, .37), .0011), cloth('Coat wool ' + name, wool, .0014, worn=.35)
    buff, lining, knit = cloth('Breeches', (.27, .21, .135), .0014), cloth('Coat facing', (.10, .088, .072), .0014), cloth('Stockings', (.40, .37, .30), .0024)
    leather, felt = worn('Leather', (.018, .010, .006), (.060, .032, .017), .48, 26), worn('Felt', (.013, .012, .011), (.020, .018, .016), .95, 40, bump=.8)
    brass = worn('Brass', (.16, .09, .03), (.42, .27, .09), .38, 60, 1, .2)
    front = lambda c, w: c[1] < 0 and abs(c[0]) < w
    g = [
        shoe(who, 'Left', leather),
        shoe(who, 'Right', leather),
        shell(who, lambda c, a: .040 * H < c[2] < .31 * H and a < .1, .003, knit, 1, name='Stockings'),
        shell(who, lambda c, a: .265 * H < c[2] < .585 * H and a < .3, .010, buff, 4, sim=.7, slack=.03, name='Breeches'),
        shell(who, lambda c, a: .52 * H < c[2] < .838 * H and a < .4, .012, linen, 5, name='Waistcoat'),
        shell(who, lambda c, a: .808 * H < c[2] < .873 * H and a < .2 and abs(c[0]) < .10 and abs(c[1] - neck.y) < .10, .008, linen, 3, name='Neckcloth'),
        shell(who, lambda c, a: (a < .5 and .555 * H < c[2] < .864 * H and not front(c, .030 + .10 * max(0, .80 - c[2] / H)) and (math.hypot(c[0], c[1] - neck.y - .01) > .058 or c[2] < .80 * H)) or (a >= .5 and reach(c) > .015), .021, wool, 5, sim=.12, slack=.07, name='Coat'),
        shell(who, lambda c, a: a > .5 and .0 < reach(c) < .125, .036, lining, 6, name='Cuffs'),
        wrap(who, .625, .325, wool, full=1.5, hem=.30, gap=16, pad=.0245, ease=.018),
        wrap(who, .615, .455, linen, full=1.0, hem=.0, gap=2, pad=.013, ease=.014),
        shell(who, lambda c, a: .268 * H < c[2] < .290 * H and a < .1, .016, buff, 2, name='Knee band')]
    if not coat:                                                     # at work in shirtsleeves
        for i in (8, 7, 6):
            old = g.pop(i)
            bpy.data.objects.remove(old if isinstance(old, bpy.types.Object) else old['o'])
        g.insert(6, shell(who, lambda c, a: (a < .5 and .60 * H < c[2] < .864 * H and math.hypot(c[0], c[1] - neck.y - .01) > .058) or (a >= .5 and reach(c) > .015), .017, linen, 5, sim=.12, slack=.07, name='Shirt sleeves'))
    if hat is not None:
        g.append(globals()['hat'](who, felt, **hat))
        g[-1]['thick'] = .0045
    for o in g[3:7]:
        o['away'] = .010
    if coat:
        g[8]['away'], g[8]['over'] = .015, True
    under = g[9] if coat else g[7]
    under.name, under['still'] = 'Waistcoat skirt', True
    under.modifiers.new('Collision', 'COLLISION')                     # the coat hangs over it
    under.collision.thickness_outer, under.collision.thickness_inner = .004, .02
    ring = [(math.cos(a) * .008, math.sin(a) * .008) for a in np.linspace(0, math.tau, 12, endpoint=False)]
    b = who['body']
    skin_at = BVHTree.FromPolygons([v.co * k for v in b.data.vertices], [p.vertices for p in b.data.polygons if max(p.vertices) < 13380])
    for z in np.linspace(.60, .80, 9):                               # buttons of the waistcoat
        x = .006
        hit = skin_at.ray_cast(Vector((x, -1, z * H)), Vector((0, 1, 0)))[0]
        y = hit.y - (.0145 if z > .625 else .021)
        g.append(rigid(who, 'Button', [(x + u, y, z * H + w) for u, w in ring] + [(x + u * .7, y - .004, z * H + w * .7) for u, w in ring], [tuple(range(12, 24))[::-1]] + [(i, (i + 1) % 12, (i + 1) % 12 + 12, i + 12) for i in range(12)], brass, 'Spine2' if z > .70 else 'Spine1'))
    f = [(8 + i, 8 + (i + 1) % 4, 12 + (i + 1) % 4, 12 + i) for i in range(4)] + [(i, (i + 1) % 4, 8 + (i + 1) % 4, 8 + i) for i in range(4)] + [(4 + i, 12 + i, 12 + (i + 1) % 4, 4 + (i + 1) % 4) for i in range(4)]
    b = who['body']                                                  # the feet are inside the shoes
    feet = {q.index for q in b.vertex_groups if q.name.endswith(('Foot', 'ToeBase')) and q.name.startswith(P)}
    b.vertex_groups.new(name='shod').add([v.index for v in b.data.vertices if v.index < 13380 and v.co.z * k < .05 * H and any(q.group in feet for q in v.groups)], 1, 'REPLACE')
    cover = b.modifiers.new('Shoes', 'MASK')
    cover.vertex_group, cover.invert_vertex_group = 'shod', True
    for side in ('Left', 'Right'):                                    # shoe buckles
        ank = bone[side + 'Foot'].head_local * k
        hit = skin_at.ray_cast(Vector((ank.x, ank.y - .062, .3)), Vector((0, 0, -1)))[0]
        n, u = Vector((0, -.42, .9)).normalized(), Vector((0, .9, .42)).normalized()
        q = [hit + n * d + Vector((sx * a, 0, 0)) + u * (sz * b_) for d in (.008, .012) for a, b_ in ((.022, .017), (.015, .011)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        g.append(rigid(who, 'Shoe buckle', q, f, brass, side + 'Foot', False))
    for sg in g:
        if sg.name.startswith('Breeches') or sg.name.startswith('Coat'):
            sg['stiff'] = True
    drape(who, g, 76, 1.6)
    out = freeze(who, g, name)
    x, z = lean, Vector((0, 1, 0))
    z = (z - x * z.dot(x)).normalized()
    m = Matrix((x, z.cross(x), z)).transposed().to_4x4()
    m.translation = gun
    if tool == 'book':
        m = Matrix.Translation(page) @ Matrix.Rotation(math.radians(24), 4, 'X')
    if tool == 'pole':
        m = Matrix.Translation(bore + Vector((-.62, 0, -.02)) * s) @ Matrix.Rotation(math.radians(-1.5), 4, 'Y')
    if tool == 'bucket':
        m = Matrix.Translation(Vector((-.268, -.078, .765)) * s)
    for o in arms.musket() if tool in ('musket', 'shoulder') else gun_tool(tool) if tool in ('pole', 'linstock', 'bucket') else cane(worn('Cane wood', (.05, .022, .010), (.11, .05, .022), .42, 20), brass, .93 * s) if tool == 'cane' else book(leather, cloth('Paper', (.60, .54, .42), .0009, worn=.2)):
        o.matrix_world = m @ o.matrix_world
        out.append(o)
    return out


def captive(seed, sex, height, posture='sit', arms='shins', color=UNDYED, stripe=None, name=None, move=100, rest=34, room=None, pose={}, **body):
    if '--quick' in sys.argv:
        move, rest = 60, 12
    look = {k: body.pop(k) for k in ('bow', 'lean', 'open_', 'feet', 'look') if k in body}
    who = person(seed, sex, height, **body)
    sc, rig = bpy.context.scene, who['rig']
    if posture == 'sit':
        down = [0, 0]
        for i in range(6 if room else 3):
            if room and i == 3:
                arms, look = fit(who, arms, dict(look, down=down), room)
                look.pop('down')
            sit(who, arms, down=down, **look).key(move)
            sc.frame_set(move)
            down[0] += lowest(who, 'Hips', 'UpLeg') + .008             # flesh gives a little on stone
            down[1] += lowest(who, 'Foot', 'Toe') + .002
        sit(who, 'wide', down=down, **look).key(move - 24)
    else:
        (lie if posture == 'lie' else lie_back)(who, **pose).key(move)
        rig.keyframe_insert('rotation_euler', frame=1)
        if posture == 'lie':
            rig.rotation_euler.y = -math.pi / 2
        else:
            rig.rotation_euler.x = -math.pi / 2
        rig.keyframe_insert('rotation_euler', frame=move)
        sc.frame_set(move)
        rig.location.z = 0
        rig.keyframe_insert('location', frame=1)
        rig.location.z = -lowest(who, 'Hips', 'Leg', 'Spine', 'Arm', 'Head') - .006
        rig.keyframe_insert('location', frame=move)
    sc.frame_set(move)
    lo, hi = reach(who)
    mid, size = (lo + hi) / 2, hi - lo
    size[:2] = np.maximum(size[:2], (room[::-1] if posture == 'lie' else room) if room else 0)
    print('> body', posture, '%.2f x %.2f' % tuple((hi - lo)[:2]), 'place', room, flush=True)
    if '--fit' in sys.argv:
        if posture == 'sit':
            q = sit(who, arms, down=down, **look)
            for n in ('Spine2', 'Neck', 'LeftArm', 'LeftForeArm', 'LeftHand', 'LeftHandMiddle3', 'LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase'):
                print('>  ', n, [round(c * who['k'], 3) for c in q.at[n].translation])
            print('>  ', arms, q.want['Left'], look)
        raise SystemExit
    sc.frame_set(1)
    Pose(who).key(1)
    sc.frame_set(1)
    coarse = dict(grid=.026) if '--quick' in sys.argv else {}
    g = wrap(who, .640 if sex == 'm' else .79, .02 if posture == 'sit' else .13, cloth('Cloth %d' % seed, color, stripe=stripe), knees=posture == 'sit', back=.30 if posture == 'sit' else 0, **coarse, **({} if posture == 'sit' else dict(hem=.17, full=1.3)))
    drape(who, [g], move + rest)
    print('> thighs under cloth %.0f%%' % (100 * covered(who, g)), flush=True)
    parts = freeze(who, [g], name or f'Person {seed}')
    return gather(parts, mid - size / 2, mid + size / 2, .03 if posture == 'sit' else .015) if room else parts


# People of the first test picture: number in web/room.json (people["400"]), body, pose
ROOM = [
    dict(sex='m', arms='shins', bow=.45, tone=.80, color=UNDYED, look=.35),
    dict(sex='f', arms='knees', bow=.85, tone=.90, age=.60, color=(.085, .10, .125)),
    dict(sex='m', arms='knees', bow=.55, tone=.70, age=.80, weight=.36, color=OCHRE, lean=-.10),
    dict(sex='m', posture='lie', eyes_shut=1, tone=.76, color=BROWN)]


def cast():
    """The people of the room beneath the soldiers' quarters: 28 who sit, 6 on their side, 6 on their back. Each is a different
    person, sized like people of web/room.json. Everyone is invented."""
    import json
    import os
    rows = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'room.json')))['people']['400']
    rng, out = random.Random(1774), []
    for posture, many in (('sit', 28), ('lie', 6), ('lie_back', 6)):
        same = sorted((r for r in rows if r[6] == posture), key=lambda r: r[3])
        for i in range(many):                                         # from the narrowest to the broadest shoulders
            part = same[i * len(same) // many:(i + 1) * len(same) // many]
            part.sort(key=lambda r: r[4])
            w, d = part[[len(part) // 4, len(part) // 2, 3 * len(part) // 4][i % 3]][3:5]
            tall = d / .330 if posture == 'sit' else d / 1.0
            wide = max(-1, min(1, (w - .47) / .07)) if posture != 'lie' else -.5
            tone = rng.uniform(.62, .95)
            base = rng.choice([UNDYED, UNDYED, BROWN, OCHRE, INDIGO, (.085, .10, .125), (.20, .16, .11), (.16, .15, .13)])
            deep = rng.uniform(.75, 1.2)
            q = dict(posture=posture, sex='m', height=round(max(1.50, min(1.76, tall)), 3), room=(w, d), breadth=wide, tone=tone, age=rng.choice([.38, .45, .52, .55, .60, .66, .74, .82]),
                     weight=round(.24 + .9 * (w - .38), 2) if posture == 'sit' else rng.uniform(.26, .38), muscle=rng.uniform(.38, .55), color=tuple(c * deep * rng.uniform(.96, 1.04) for c in base))
            if posture == 'sit':
                q.update(arms=('knees', 'rest', 'knees')[i % 3] if w < .475 else ('shins', 'knees', 'shins', 'rest')[i % 4], bow=rng.uniform(.38, .95), look=rng.uniform(-.55, .55), lean=rng.uniform(-.10, .10), eyes_shut=rng.choice([.35, .45, .6, 1]))
            elif posture == 'lie':
                q.update(eyes_shut=1, pose=dict(bend=rng.uniform(.6, 1.2), hand=rng.uniform(.5, 1.3)))
            else:
                q.update(eyes_shut=rng.choice([.6, 1, 1]), pose=dict(spread=rng.uniform(.8, 1.15), hands=['belly', 'Left', 'Right', 'none'][i % 4], look=rng.uniform(-.6, .6)))
            out.append(q)
    return out


def grouped(objects, name):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    for o in objects:
        o.parent, o.matrix_parent_inverse = e, Matrix()
    return e


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    base = floor()
    if '--member' in args:
        i = int(args[args.index('--member') + 1])
        q = cast()[i]
        print('> member', i, q, flush=True)
        e = grouped(captive(seed=200 + i, **q), 'Member %02d' % i)
        e['posture'], e['w'], e['d'] = q['posture'], *q['room']
    elif '--soldier' in args:
        role = args[args.index('--soldier') + 1]
        grouped(soldier(name=role, **STAFF[role]), role)
    else:
        room = [(.42, .52), (.45, .50), (.50, .52), (.25, 1.65)]
        only = [int(args[args.index('--only') + 1])] if '--only' in args else range(len(ROOM))
        tall = [float(v) for v in args[args.index('--heights') + 1].split(',')] if '--heights' in args else [1.64, 1.55, 1.62, 1.66]
        for i in only:
            e = grouped(captive(seed=11 + i, height=tall[i], room=room[i] if '--tight' in args else None, **ROOM[i]), 'Person %d' % i)
            e.location.x = 0 if '--apart' not in args else i * 1.0
    bpy.data.objects.remove(base)
    for i in bpy.data.images:                                         # found again wherever the file goes
        i.filepath = bpy.path.abspath(i.filepath)
    bpy.ops.wm.save_as_mainfile(filepath=args[0], relative_remap=False)
