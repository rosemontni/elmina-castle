"""Procedural gallery in survey coordinates. Lighting belongs to the caller."""
from math import sin, cos, pi
from random import Random

import bpy

FLOOR = -.80
# Median cap height and clipped corners from check_barrier.py.
POST_HEIGHT = 1.28
POSTS = [(-4.96,-1.24),(.09,-1.24),(5.01,-1.24),
         (6.17,-.03),(6.17,3.30),(6.17,6.75),
         (5.04,7.87),(0,7.87),(-5.00,7.87),
         (-6.21,6.75),(-6.21,3.32),(-6.21,-.03)]


def material(name, rgb, rough=.6):
    m = bpy.data.materials.new('Gallery '+name)
    m.diffuse_color = (*rgb,1)
    m.use_nodes = True
    shader = next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs['Base Color'].default_value = m.diffuse_color
    shader.inputs['Roughness'].default_value = rough
    return m,shader


def oak():
    m,b = material('oak',(.54,.26,.09),.35)
    tree = m.node_tree
    node,link = tree.nodes.new,tree.links.new
    # Board-local coordinates include a random offset to break grain at joints.
    uv = node('ShaderNodeTexCoord')
    scale = node('ShaderNodeVectorMath')
    scale.operation = 'MULTIPLY'
    scale.inputs[1].default_value = (1.6,44,1)
    link(uv.outputs['UV'],scale.inputs[0])
    noise = node('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 1
    noise.inputs['Detail'].default_value = 5
    link(scale.outputs[0],noise.inputs[0])
    tint = node('ShaderNodeAttribute')
    tint.attribute_name = 'Board'
    mix = node('ShaderNodeMixRGB')
    mix.inputs[0].default_value = .48
    link(noise.outputs[0],mix.inputs[1])
    link(tint.outputs['Fac'],mix.inputs[2])
    ramp = node('ShaderNodeValToRGB')
    lo,hi = ramp.color_ramp.elements
    lo.color,hi.color = (.32,.083,.014,1),(.82,.36,.116,1)
    link(mix.outputs[0],ramp.inputs[0])
    link(ramp.outputs[0],b.inputs['Base Color'])
    bump = node('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .12
    bump.inputs['Distance'].default_value = .002
    link(noise.outputs[0],bump.inputs['Height'])
    link(bump.outputs[0],b.inputs['Normal'])
    return m


def build_gallery():
    rng = Random(408)
    objects = {}

    def mesh(name,verts,faces,mat,smooth=False):
        data = bpy.data.meshes.new(name)
        data.from_pydata(verts,[],faces)
        data.materials.append(mat)
        if smooth:
            for f in data.polygons:
                f.use_smooth = True
        data.update()
        obj = bpy.data.objects.new(name,data)
        bpy.context.scene.collection.objects.link(obj)
        objects[name] = obj
        return data

    wall,_ = material('plaster',(.84,.81,.75))
    corners = [(-19,-14),(14.6,-14),(14.6,21),(-19,21)]
    mesh('Gallery walls',[(x,y,z) for z in (FLOOR-.1,16) for x,y in corners],
         [(i,i+4,(i+1)%4+4,(i+1)%4) for i in range(4)],wall)
    joint,_ = material('joints',(.11,.046,.018))
    mesh('Oak joints',[(x,y,FLOOR-.005) for x,y in corners],[(0,1,2,3)],joint)
    verts,faces,coords,tones = [],[],[],[]
    for row in range(125):
        y = -14+.28*row
        x = -19-rng.uniform(0,5)
        while x<14.6:
            length = rng.uniform(3.2,7.5)
            a,b = max(x,-19),min(x+length-.002,14.6)
            x += length
            if b<=a:
                continue
            faces.append(tuple(range(len(verts),len(verts)+4)))
            offset = rng.uniform(0,50)
            for u,v in ((a,0),(b,0),(b,.278),(a,.278)):
                verts.append((u,v+y,FLOOR))
                coords.append((u+offset,v+offset))
            tones.append(rng.uniform(.16,.84))
    floor = mesh('Oak strips',verts,faces,oak())
    uv = floor.uv_layers.new()
    for loop,coord in zip(uv.data,coords):
        loop.uv = coord
    floor.attributes.new('Board','FLOAT','FACE').data.foreach_set('value',tones)

    linen,bsdf = material('voile',(.91,.90,.87))
    tree = linen.node_tree
    trans = tree.nodes.new('ShaderNodeBsdfTranslucent')
    mix = tree.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value = .38
    out = next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
    tree.links.new(bsdf.outputs[0],mix.inputs[1])
    tree.links.new(trans.outputs[0],mix.inputs[2])
    tree.links.new(mix.outputs[0],out.inputs[0])
    verts,faces = [],[]
    for i in range(1201):
        y = -14+i*35/1200
        for j,h in enumerate((0,.06,.19,.42,1,2,4,7,11,16.8)):
            phase = y*10+1.2*sin(y*1.7)+.67*sin(3*y+h*.23)+.26*sin(5*y-h*.41)
            fold = .123*sin(phase)+.039*sin(2*phase+.7)+.04*cos(y*2)
            hem = max(0,1-h/.42)
            x = 14+fold-hem**2*(.11+.09*cos(phase*1.5)+.045*sin(y*4))
            k = len(verts)
            verts.append((x,y,FLOOR+h+hem*.044*(1+sin(phase))))
            if i and j:
                faces.append((k-11,k-10,k,k-1))
    mesh('Pleated curtain',verts,faces,linen,True)
    steel,b = material('brushed steel',(.63,.63,.61),.32)
    b.inputs['Metallic'].default_value = 1
    next(socket for socket in b.inputs if socket.name.startswith('Anisotropic') and socket.type=='VALUE').default_value = .5
    verts,faces = [],[]
    top = POST_HEIGHT
    profile = [(.001,0),(.144,0),(.15,.004),(.15,.012),(.145,.016),
               (.03,.023),(.024,.028),(.024,top-.012),(.025,top-.01),
               (.025,top-.003),(.022,top),(.001,top)]
    for x,y in POSTS:
        start = len(verts)
        for j,(r,h) in enumerate(profile):
            for i in range(48):
                t = 2*pi*i/48
                k = len(verts)
                verts.append((x+r*cos(t),y+r*sin(t),FLOOR+h))
                if j:
                    q = start+j*48+(i+1)%48
                    faces.append((k-48,q-48,q,k))
        faces.extend([tuple(reversed(range(start,start+48))),tuple(range(k-47,k+1))])
    mesh('Steel posts',verts,faces,steel,True)
    cord,_ = material('cord',(.86,.84,.80))
    curve = bpy.data.curves.new('Barrier','CURVE')
    curve.dimensions = '3D'
    curve.bevel_depth = .0045
    curve.bevel_resolution = 3
    curve.materials.append(cord)
    for (x,y),(u,v) in zip(POSTS,POSTS[1:]+POSTS[:1]):
        spline = curve.splines.new('POLY')
        spline.points.add(32)
        for i,p in enumerate(spline.points):
            t = i/32
            p.co = (x+t*(u-x),y+t*(v-y),FLOOR+top-.017-.0048*((x-u)**2+(y-v)**2)*t*(1-t),1)
    obj = bpy.data.objects.new('White rope',curve)
    bpy.context.scene.collection.objects.link(obj)
    objects[obj.name] = obj
    return objects

