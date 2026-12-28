"""Optional Dutch-period staff for the Elmina camera path. See film_staff.md."""
import bpy
from math import sin, cos, pi, atan2
from mathutils import Vector

K = 1 / 7
# Role, position, facing point, scale, head turn (radians)
CAST = [
    ('Outer sentry', 3.45, -18.65, 4.3, -22, 1.02, .20),
    ('Court sentry', 13.85, 3.1, 9.4, -.5, .975, -.18),
    ('Clerk', 18.1, 12.85, 19.2, 12.32, 1., -.32),
    ('Company agent', 19.2, 12.32, 18.1, 12.85, 1.035, .28),
    ('Stair sentry', 30.25, 19.63, 29.8, 17.2, .99, -.22),
]
COLORS = dict(coat=(.057,.084,.108), umber=(.14,.081,.047), felt=(.029,.024,.021),
              flax=(.59,.481,.32), shirt=(.81,.754,.61), brass=(.43,.26,.09),
              leather=(.088,.048,.027), wood=(.21,.092,.042), iron=(.11,.106,.095),
              face=(.415,.274,.182), hair=(.094,.065,.046), stockings=(.44,.414,.337))

def figure(role,turn):
    # Coordinates in metres. Front faces local -Y. One mesh per person.
    verts,faces,colors=[],[],[]
    guard='sentry' in role
    cloth='coat' if guard else ('umber' if role=='Company agent' else 'flax')
    def loft(mat,rings):
        start=len(verts); n=len(rings[0])
        for ring in rings: verts.extend(ring)
        faces.append(tuple(reversed(range(start,start+n))))
        for r in range(len(rings)-1):
            for j in range(n):
                a=start+r*n+j; b=start+r*n+(j+1)%n
                faces.append((a,b,b+n,a+n))
        end=start+(len(rings)-1)*n
        faces.append(tuple(range(end,end+n)))
        colors.extend([mat]*(2+n*(len(rings)-1)))
    def form(mat,x,y,levels):
        loft(mat,[[(x+rx*cos(i*pi/10), y+ry*sin(i*pi/10), z) for i in range(20)]
                  for z,rx,ry in levels])
    def ball(mat,x,y,z,w,d,h):
        form(mat,x,y,[(z+h*sin(i*.31),w*cos(i*.31),d*cos(i*.31)) for i in range(-5,6)])
    def rod(mat,a,b,r,s=None):
        v=(Vector(b)-Vector(a)).normalized()
        u=v.orthogonal().normalized(); t=v.cross(u)
        loft(mat,[[Vector(p)+radius*(u*cos(i*pi/8)+t*sin(i*pi/8)) for i in range(16)]
                  for p,radius in ((a,r),(b,s or r))])
    for sign in (-1,1):
        x=sign*.112; y=sign*(.066 if guard else .035)
        form('felt',x,y-.048,[(0,.055,.129),(.038,.065,.14),(.064,.062,.127),(.105,.047,.064)])
        ball('brass',x,y-.118,.083,.028,.012,.009)
        form('stockings',x,y,[(.065,.039,.042),(.17,.036,.039),(.31,.054,.065),(.43,.049,.051),(.52,.055,.055)])
        rod('umber' if guard else 'felt',(x,y,.448),(sign*.083,0,.923),.058,.104)
    form(cloth,0,0,[(.655,.259,.184),(.89,.206,.158),(1.07,.152,.113),
                     (1.28,.194,.135),(1.385,.21,.118),(1.44,.137,.093),(1.46,.088,.078)])
    form('shirt',0,-.015,[(1.395,.093,.091),(1.49,.072,.071)])
    ball('shirt',0,-.115,1.39,.043,.042,.069)
    for sign in (-1,1):
        elbow=(sign*.234,.018 if guard else -.02,1.071)
        wrist=(sign*.269,-.16,1.05) if guard and sign==1 else (sign*.216,-.09,.846)
        if not guard:
            wrist=(sign*.122,-.24,1.126) if role=='Clerk' else (sign*.066,.196,1.02)
        # One tapered sleeve, rounded into the slope of the coat at the neck.
        rings = [(1.071,.234,.062,.062), (1.18,.219,.068,.073),
                 (1.29,.198,.078,.090), (1.34,.183,.083,.098),
                 (1.37,.169,.087,.098), (1.40,.151,.082,.087),
                 (1.426,.129,.065,.070), (1.448,.091,.030,.044)]
        loft(cloth,[[(sign*x+rx*cos(i*pi/10),
                      elbow[1]*max(0,(1.34-z)/.269)+ry*sin(i*pi/10),z)
                     for i in range(20)] for z,x,rx,ry in rings])
        ball(cloth,*elbow,.064,.063,.066)
        rod(cloth,elbow,wrist,.062,.046)
        v=(Vector(wrist)-Vector(elbow)).normalized()
        rod('leather' if guard else cloth,Vector(wrist)-v*.068,wrist,.065,.058)
        rod('shirt',wrist,Vector(wrist)+v*.026,.044)
        ball('face',*(Vector(wrist)+v*.061),.039,.054,.055)
    for side in (-1,1):
        rod(cloth,(side*.087,-.147,.931),(side*.176,-.093,.917),.018)
        rod(cloth,(side*.043,-.14,1.28),(side*.128,-.071,1.423),.029)
    if guard:
        form('leather',0,0,[(1.016,.169,.132),(1.073,.164,.125)])
        ball('brass',0,-.13,1.045,.044,.009,.026)
        # Shoulder arm resting on the ground, parallel to the body.
        form('wood',.281,-.222,[(0,.033,.062),(.25,.031,.052),(.44,.025,.026),(.6,.026,.041),(1.27,.017,.021)])
        rod('iron',(.281,-.248,.5),(.281,-.248,1.514),.018,.013)
        for z in (.56,.94,1.23):
            rod('brass',(.281,-.233,z),(.281,-.233,z+.018),.026)
        ball('iron',.307,-.224,.535,.013,.062,.021)
    if role=='Clerk':
        for mat,z in [('leather',1.142),('shirt',1.154)]:
            loft(mat,[[(x,y,z+dz-.32*(y+.3)) for x,y in [(-.15,-.42),(.15,-.42),(.15,-.19),(-.15,-.19)]] for dz in (0,.01)])
    start=len(verts)
    form('face',0,-.01,[(1.451,.049,.065),(1.488,.068,.087),(1.56,.085,.102),(1.625,.087,.098),(1.687,.066,.077)])
    ball('face',0,-.108,1.553,.017,.023,.029)
    for side in (-1,1):
        ball('face',side*.084,0,1.55,.014,.021,.032)
    ball('hair',0,.04,1.608,.093,.091,.11)
    ball('hair',0,.105,1.51,.045,.04,.073)
    if role!='Clerk':
        form('felt',0,0,[(1.631,.108,.121),(1.728,.097,.106),(1.741,.08,.09)])
        form('leather',0,0,[(1.646,.109,.122),(1.677,.106,.118)])
        def brim(f,dz):
            pts=[]
            for i in range(48):
                a=i*pi/24; l=(1+sin(3*a))/2
                radius=.103+f*(.056+.071*l)
                pts.append((radius*cos(a),radius*sin(a),1.64+dz+f*(.088-.107*l)))
            return pts
        # Annular turned brim, with the inner rim inside the crown.
        n=len(verts)
        for f,dz in ((0,0),(.62,0),(1,0),(1,.009),(.62,.009),(0,.009)):
            verts.extend(brim(f,dz))
        for j in range(5):
            for i in range(48):
                a=n+j*48+i; b=n+j*48+(i+1)%48
                faces.append((a,b,b+48,a+48));colors.append('felt')
    for i in range(start,len(verts)):
        x,y,z=verts[i]
        verts[i]=(x*cos(turn)-y*sin(turn),x*sin(turn)+y*cos(turn),z)
    mesh=bpy.data.meshes.new(role)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    for name,rgb in COLORS.items():
        mat=bpy.data.materials.get('Staff '+name) or bpy.data.materials.new('Staff '+name)
        mat.diffuse_color=(*rgb,1)
        mat.use_nodes=True
        shader=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        shader.inputs['Base Color'].default_value=(*rgb,1)
        shader.inputs['Roughness'].default_value=.82
        mesh.materials.append(mat)
    for p,col in zip(mesh.polygons,colors):
        p.material_index=list(COLORS).index(col)
        p.use_smooth=len(p.vertices)==4
    return mesh,start

def add_staff():
    sc=bpy.context.scene
    if bpy.data.collections.get('Company personnel'):
        raise RuntimeError('Staff already loaded')
    layer=bpy.data.collections.new('Company personnel')
    sc.collection.children.link(layer)
    dg=bpy.context.evaluated_depsgraph_get()
    for role,x,y,tx,ty,scale,turn in CAST:
        ok,pt,_,_,floor,_=sc.ray_cast(dg,Vector((x,y,.45))*K,Vector((0,0,-1)),distance=1.1*K)
        if not ok: raise RuntimeError('No support for '+role)
        mesh,neck=figure(role,turn)
        o=bpy.data.objects.new(role,mesh)
        o['neck_index']=neck
        o.location=(x*K,y*K,pt.z)
        o.scale=(scale*K,)*3
        o.rotation_euler.z=atan2(tx-x,y-ty)
        # Raised painted pavers differ by nearly 3 cm. Fit each shoe
        # separately, blending the small correction out below the knee.
        a=o.rotation_euler.z
        for sign in (-1,1):
            u=sign*.112
            v=sign*(.066 if 'sentry' in role else .035)-.048
            heights=[]
            for offset in (-.08,0,.08):
                xx=x+scale*(u*cos(a)-(v+offset)*sin(a))
                yy=y+scale*(u*sin(a)+(v+offset)*cos(a))
                hit,at,*_=sc.ray_cast(dg,Vector((xx,yy,.45))*K,Vector((0,0,-1)),distance=K)
                if hit: heights.append(at.z)
            if not heights: raise RuntimeError('Unsupported shoe: '+role)
            delta=(max(heights)-pt.z)/(scale*K)
            for vertex in mesh.vertices:
                vx,vy,vz=vertex.co
                if abs(vx-u)<.081 and vz<.42:
                    vertex.co.z+=delta*min(1,(.42-vz)/.3)
        mesh.update()
        layer.objects.link(o)
        print(role,floor.name,round(pt.z/K,3),flush=True)
    bpy.context.view_layer.update()
    return layer

def pose_staff(layer,t):
    """Small turns toward the approach. Pass the film time in seconds."""
    timing={'Outer sentry':(20.3,22.1,.43),'Court sentry':(30.6,32.8,-.41),
            'Clerk':(33.1,35.3,-.22),'Company agent':(34.8,36.4,.29),
            'Stair sentry':(41.1,44.8,.92)}
    for o in layer.objects:
        a,b,angle=timing[o.name]
        q=max(0,min(1,(t-a)/(b-a)))
        yaw=angle*q*q*(3-2*q)
        delta=yaw-o.get('previous_yaw',0.)
        if abs(delta)<1e-9:continue
        c,s=cos(delta),sin(delta)
        for v in o.data.vertices[o['neck_index']:]:
            x,y,z=v.co
            v.co=(x*c-y*s,x*s+y*c,z)
        o['previous_yaw']=yaw
        o.data.update()

