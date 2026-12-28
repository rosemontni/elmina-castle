"""Castle details. XZ profiles face -Y. All coordinates are baked into the mesh."""
import json
from math import sin, cos, pi, sqrt
from pathlib import Path
from random import Random

import bmesh
import bpy
from mathutils import Vector, geometry
from materials import mat

N, W, C = 'NAVY', 'WALL', 'CAP'


def arc(x, z, rx, rz, a=0, b=pi, n=20):
    return [(x+rx*cos(u), z+rz*sin(u)) for u in
            (a+(b-a)*i/n for i in range(n+1))]


def arch(w, h, rise=None):
    r = min(w/2, h*.7) if rise is None else rise
    return [(-w/2, 0), (w/2, 0)] + arc(0, h-r, w/2, r)


class Parts:
    def __init__(self):
        self.bm = bmesh.new()
        self.colors = []

    def color(self, name):
        if name not in self.colors:
            self.colors.append(name)
        return self.colors.index(name)

    def solid(self, loops, pos, color):
        """Extrude closed rings, including counters, along an arbitrary axis."""
        bm = self.bm
        idx = self.color(color)
        pts = [p for ring in loops for p in ring]
        layers = [[bm.verts.new(pos(x,z,i)) for x,z in pts] for i in range(2)]

        def face(vs):
            bm.faces.new(vs).material_index = idx

        if len(loops)==1:
            for layer in layers:
                face(layer)
        else:
            for tri in geometry.tessellate_polygon([[Vector(p) for p in l] for l in loops]):
                for layer in layers:
                    face([layer[k] for k in tri])
        a,b = layers
        start = 0
        for ring in loops:
            for i in range(start,start+len(ring)):
                j = i-1 if i>start else start+len(ring)-1
                face([a[j],a[i],b[i],b[j]])
            start += len(ring)

    def profile(self, p, y, depth, c=W, holes=()):
        self.solid([p,*holes], lambda x,z,i:(x,y+i*depth,z), c)

    def box(self,x,y,z,w,d,h,c=W):
        self.profile([(x-w/2,z),(x+w/2,z),(x+w/2,z+h),(x-w/2,z+h)],y,d,c)

    def flat(self,p,z,h,c):
        self.solid([p], lambda x,y,i:(x,y,z+i*h), c)

    def finish(self,name,bevel=.005,segments=2):
        bm = self.bm
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        if name in ('Bridge parapet','Outer portal'):
            # Remove unnecessary cap diagonals before rounding carved profiles.
            bmesh.ops.dissolve_limit(bm,angle_limit=.001,verts=list(bm.verts),edges=list(bm.edges))
        if bevel:
            edges = [e for e in bm.edges if e.calc_face_angle(0)>.45]
            bmesh.ops.bevel(bm,geom=edges,offset=bevel,segments=segments,
                            affect='EDGES',clamp_overlap=True)
        mesh = bpy.data.meshes.new(name)
        for c in self.colors:
            mesh.materials.append(mat(c))
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        obj = bpy.data.objects.new(name,mesh)
        bpy.context.scene.collection.objects.link(obj)
        return obj


def _joinery(w,h,seed,style,curved=False):
    m = Parts()
    rng = Random(seed)
    t = min(.024,w*.09,h*.09)
    r = min(w*.5,h*.33) if curved else 0
    if curved:
        m.profile(arch(w,h,r),-.012,.014,N)
        band = arc(0,h-r,w/2,r)+arc(0,h-r,w/2-t,r-t,pi,0)
        m.profile(band,-.036,.025,N)
    else:
        m.box(0,-.012,0,w,.014,h,N)
        m.box(0,-.036,h-t,w,.025,t,N)
    for s in (-1,1):
        m.box(s*(w-t)/2,-.036,t,t,.025,h-t-(r or t),N)
    m.box(0,-.036,0,w,.025,t,N)
    if style!='panel':
        mid = rng.uniform(-.08,.08)*t
        m.box(mid,-.035,t,t*.87,.024,h-2*t,N)
        for s in (-1,1):
            x = s*(w/4-t*.28)+mid/2
            width = w/2-1.48*t-s*mid
            if style=='shutter':
                pitch = (h-2*t)/5
                for j in range(5):
                    z = t+j*pitch
                    edge = w/2-t
                    if r and z+pitch>h-r:
                        edge *= sqrt(max(0,1-((z+.76*pitch-h+r)/(r-t))**2))
                    outer = s*edge
                    inner = mid+s*t*.44
                    lip = rng.uniform(.028,.033)
                    m.solid([[(-lip,z),(-lip,z+pitch*.3),(-.011,z+pitch),
                              (-.009,z)]],lambda y,b,i:((inner,outer)[i],y,b),N)
            elif curved:
                for j in range(3):
                    u = x+(j-1)*width/3
                    top = h-r+(r-t)*sqrt(max(0,1-((abs(u)+width/7)/(w/2-t))**2))
                    m.box(u,-.022,t,width*.30,.011,top-t,N)
                m.box(x,-.029,t*2,width,.009,t,N)
            else:
                split = h*rng.uniform(.47,.49)
                m.box(x,-.034,split,width,.023,t,N)
                for lo,hi in [(t,split),(split+t,h-t)]:
                    m.box(x,-.024,lo+t*.55,width-t,.013,hi-lo-1.1*t,N)
    return m.finish(('Arch ' if curved else '')+style,.004,1 if style=='shutter' else 2)


def shutter_window(w,h,seed=0):
    return _joinery(w,h,seed,'shutter')


def panel_window(w,h,seed=0):
    return _joinery(w,h,seed,'panel')


def arch_shutter(w,h,seed=0):
    return _joinery(w,h,seed,'shutter',True)


def panel_door(w,h,seed=0):
    return _joinery(w,h,seed,'door')


def arch_door(w,h,seed=0):
    return _joinery(w,h,seed,'door',True)


def arch_trim(w,h,t=.045,depth=.05,seed=0,recess=.15):
    m = Parts()
    r = min(w/2,h*.7)*Random(seed).uniform(.98,1)
    outer = arch(w+2*t,h+t,r+t)
    inner = arch(w,h,r)
    m.profile([outer[0],inner[0]]+inner[:0:-1]+outer[1:],-depth,depth+recess,N)
    m.profile(inner,recess-.001,.005,'DARK')
    return m.finish('Arch reveal',.0018)


def gate_portal():
    m = Parts()
    side = [(1,0),(1,.63),(.81,.63),(.81,.53)]
    side += [(.81-.47*sin(i*pi/24),1-.47*cos(i*pi/24)) for i in range(1,13)]
    opening = arch(.52,.84)
    outline = [opening[0]]+opening[:0:-1]+side+[(-x,z) for x,z in reversed(side)]
    holes = [arc(x,.36,.135,.135,0,2*pi,40)[:-1] for x in (-.57,.57)]
    m.profile(outline,-.30,.30,W,holes)
    m.box(0,-.334,.99,.81,.355,.055)
    for y,rx,rz,c in [(-.303,.395,.305,C),(-.315,.371,.267,W)]:
        m.profile(arc(0,1.044,rx,rz),y,-y,c)
    m.box(0,-.343,1.035,.84,.36,.027)
    return m.finish('Outer portal',.004,1)


def gate_relief():
    m = Parts()
    m.box(0,-.12,0,1.15,.123,.077)
    for s in (-1,1):
        m.box(s*.268,-.093,.077,.119,.095,.406)
        spiral = []
        for i in range(37):
            a = i*pi*1.55/36
            radius = .15-.022*a
            spiral.append((.45-radius*cos(a),.226-radius*sin(a)))
        for sign in (1,-1):
            if sign==1:
                ribbon = []
            ribbon.extend([(s*(x+sign*.033*cos(i*pi*1.55/36)),
                            z+sign*.033*sin(i*pi*1.55/36))
                           for i,(x,z) in list(enumerate(spiral))[::sign]])
        m.profile(ribbon,-.073,.074)
    crown = [(0,.39),(.12,.415),(.19,.46),(.218,.589),(.202,.61),
             (.149,.545),(.078,.532),(.035,.55),(.093,.604),(.082,.632),
             (.046,.629),(0,.592)]
    m.profile(crown+[(-x,z) for x,z in crown[-2:0:-1]],-.101,.107)
    for x,z,r in [(-.098,.76,.064),(.098,.76,.064),(0,.91,.09)]:
        vs = bmesh.ops.create_uvsphere(m.bm,u_segments=20,v_segments=12,radius=r)['verts']
        bmesh.ops.translate(m.bm,verts=vs,vec=(x,-.022,z))
    return m.finish('Gate relief',.005)


def timber_stair():
    """Lower flight climbs left to a square landing, upper climbs toward +Y."""
    m = Parts()
    m.box(0,-.96,.37,.32,.32,.05,C)
    for x in (-.13,.13):
        for y in (-.93,-.67):
            m.box(x,y-.021,0,.043,.042,.38,C)
    for upper,n,length,rise in [(False,5,.45,.42),(True,7,.64,.59)]:
        base = .42 if upper else 0
        def xyz(u,v,z):
            return (v,-.64+u,base+z) if upper else (.16+length-u,-.80+v,base+z)
        for i in range(n):
            x,y,z = xyz((i+.5)*length/n,0,(i+1)*rise/n)
            d = length/n*.91
            m.box(x,y-(d if upper else .25)/2,z-.031,
                  .25 if upper else d,d if upper else .25,.031,C)
        for v in (-.137,.137):
            m.solid([[(0,0),(length,rise-.076),(length,rise+.023),(0,.095)]],
                    lambda u,z,i:xyz(u,v+(i-.5)*.035,z),C)
            for u in (0,length):
                x,y,z = xyz(u,v,rise*u/length)
                m.profile([(x-.023,z),(x+.023,z),(x+.023,z+.285),
                           (x,z+.321),(x-.023,z+.285)],y-.022,.044)
    return m.finish('Timber stair')


def lower_stair():
    """Five open boards below the front landing, before the front stair survey shift."""
    m = Parts()
    # Two edges of the landing and the two foot posts define a tapered run.
    left, right = Vector((3.05,.34)), Vector((3.27,.49))
    toe_l, toe_r = Vector((3.59,.19)), Vector((3.60,.41))

    def point(f,side):
        a,b = left.lerp(toe_l,f),right.lerp(toe_r,f)
        return a.lerp(b,side)

    for side in (0,1):
        def rail(f,z,k):
            pos = point(f,side+(k-.5)*.13)
            return pos.x,pos.y,z
        m.solid([[(-.025,1.422),(.997,1.28),(1.02,1.28),
                  (1.02,1.337),(-.025,1.507)]],rail,C)
    for i in range(5):
        f = i*.2+.022
        z = 1.49-(i+1)*.035
        poly = [tuple(point(u,v)) for u,v in
                ((f,.045),(f+.151,.045),(f+.151,.955),(f,.955))]
        m.flat(poly,z-.024,.024,C)
    return m.finish('Front stair lower',.002)


def balcony_stair():
    m = Parts()
    # Stage top is .117 world units above the shifted base, local Z scale 1.33.
    # Leave the plinth embedded, with all five tread surfaces above the paving.
    floor = .09
    landing = .366
    pitch = (.504-.18)/5
    p = arch(.206,floor+.184)
    m.profile([p[0]]+p[:0:-1]+[(.18,0),(.18,landing-.014),
              (-.18,landing-.014),(-.18,0)],-.57,.57)
    m.box(0,-.57,landing-.014,.36,.57,.014,C)
    for s in (-1,1):
        for i in range(5):
            x = s*(.18+(i+.5)*pitch)
            h = floor+(landing-floor)*(5-i)/6
            m.box(x,-.57,0,pitch,.57,h-.012)
            m.box(x,-.57,h-.012,pitch,.57,.012,C)
        m.box(s*.147,-.54,landing,.058,.066,.75-landing)
        m.box(s*.18,-.57,.791,.026,.57,.109)
    m.box(0,-.598,.75,.40,.598,.041)
    m.box(0,-.57,.791,.34,.57,.009,C)
    m.box(0,-.598,.791,.386,.028,.109)
    return m.finish('Balcony',.003)


def beehive_steps(r=.24,h=.33,treads=6):
    if not isinstance(treads,int) or treads<1:
        raise ValueError('treads must be a positive integer')
    m = Parts()
    rise = h/treads
    for j in range(treads):
        radius = r*(1-.635*j/max(1,treads-1))
        p = [(0,0)]+arc(0,0,radius,radius,-pi/2,0)
        # C1: each riser slopes towards the centre below a narrow grey tread.
        taper = .49*r/treads
        m.solid([p],lambda x,y,i:(x*(1-i*taper/radius),y*(1-i*taper/radius),
                                  (j+i*.84)*rise),W)
        m.flat([(x*(1-taper/radius),y*(1-taper/radius)) for x,y in p],
               (j+.84)*rise,rise*.16,C)
    return m.finish('Quarter steps',.002)


# Centred on the arch, normalized to the width and height of the parapet.
# The side rows descend from the three openings at the crown (photo 163548188).
BRIDGE_PORTS = ((-.422,.235),(-.331,.401),(-.244,.565),
                (-.133,.764),(.002,.782),(.131,.771),
                (.245,.582),(.336,.421),(.423,.254))


def arched_bridge(w=.75,h=.42,t=.08):
    m = Parts()
    p = arch(w*.24,h*.49)
    side = [(w*.5,0),(w*.5,h*.29),(w*.173,h)]
    holes = [[((x+a)*w,(z+b)*h) for a,b in
              ((-.026,-.078),(.026,-.078),(.026,.025),(.001,.088),(-.026,.027))]
             for x,z in BRIDGE_PORTS]
    m.profile([p[0]]+p[:0:-1]+side+[(-x,z) for x,z in reversed(side)],-t,t,W,holes)
    return m.finish('Bridge parapet',.00036,1)


def lettering(kind):
    widths = dict(title=1.75,dates=1.8,gate=.62,signature=.42,skull=.36)
    loops = json.loads((Path(__file__).parent/'lettering'/(kind+'.json')).read_text())
    xs,zs = zip(*(p for ring in loops for p in ring))
    scale = widths[kind]/(max(xs)-min(xs))
    cx,cz = (max(xs)+min(xs))/2,(max(zs)+min(zs))/2
    rings = [[((x-cx)*scale,(z-cz)*scale) for x,z in ring] for ring in loops]
    m = Parts()
    if kind=='skull':
        for ring in rings[:2]:
            m.profile(ring,-.001,.001,W)
    color = 'LETTER_RED' if kind in ('title','gate') else 'LETTER_BLACK'
    # Tessellate each island with just its own holes. Islands in holes
    # (the eyes, nose and teeth) start new solids.
    groups = []
    depths = []
    for j,ring in enumerate(rings):
        x,y = ring[0]
        for k in reversed(range(j)):
            poly = rings[k]
            if sum((b>y)!=(d>y) and x<a+(y-b)*(u-a)/(d-b)
                   for (a,b),(u,d) in zip(poly,poly[1:]+poly[:1]))%2:
                depths.append(depths[k]+1)
                if depths[-1]%2:
                    groups[k].append(ring)
                break
        else:
            depths.append(0)
        groups.append([] if depths[-1]%2 else [ring])
    for group in groups:
        if group:
            m.solid(group,lambda x,z,i:(x,-.002+i*(.001 if kind=='skull' else .002),z),color)
    return m.finish(kind,0)


def _cross(a,b,p):
    return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])


def _clip(poly,border):
    for a,b in zip(border[-1:]+border,border):
        if not poly:
            break
        out = []
        prev = poly[-1]
        v = _cross(a,b,prev)
        for p in poly:
            u = _cross(a,b,p)
            if (u<0<v or v<0<u):
                f = v/(v-u)
                out.append(tuple(x+f*(y-x) for x,y in zip(prev,p)))
            if u>=0:
                out.append(p)
            prev,v = p,u
        poly = out
    # Blender stores float32 coordinates. Coalesce sub-micron slivers where
    # intersection vertices round onto an adjacent corner.
    return [q for j,q in enumerate(poly)
            if (q[0]-poly[j-1][0])**2+(q[1]-poly[j-1][1])**2>1e-12]


def _area(p):
    return sum(x*v-y*u for (x,y),(u,v) in zip(p,p[1:]+p[:1]))*.5


def _wash(ink,base):
    name = 'Wash_'+ink
    if not bpy.data.materials.get(name):
        wash = mat('STREAK_'+ink).copy()
        wash.name = name
        wash.diffuse_color = tuple(.42*a+.58*b for a,b in zip(
            wash.diffuse_color,mat('STONE_'+base).diffuse_color))
        shader = next(n for n in wash.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        shader.inputs['Base Color'].default_value = wash.diffuse_color
    return name


def _too_close(a,b,gap):
    """Check both sets of vertices against opposite edges, including crossings."""
    g2 = gap*gap
    for p,q in ((a,b),(b,a)):
        # A fully enclosed polygon has no edge crossings.
        px,py = q[0]
        if sum((y>py)!=(v>py) and px<x+(py-y)*(u-x)/(v-y)
               for (x,y),(u,v) in zip(p,p[1:]+p[:1]))%2:
            return True
        for (x,y),(u,v) in zip(p,p[1:]+p[:1]):
            dx,dy = u-x,v-y
            length2 = dx*dx+dy*dy
            left,right = min(x,u)-gap,max(x,u)+gap
            low,high = min(y,v)-gap,max(y,v)+gap
            for i,(r,t) in enumerate(q):
                if left<r<right and low<t<high:
                    f = max(0,min(1,((r-x)*dx+(t-y)*dy)/length2))
                    if (r-x-f*dx)**2+(t-y-f*dy)**2 < g2:
                        return True
                if p is a:
                    h,k = q[i-1]
                    if ((r<left and h<left) or (r>right and h>right) or
                        (t<low and k<low) or (t>high and k>high)):
                        continue
                    if ((dx*(t-y)-dy*(r-x))*(dx*(k-y)-dy*(h-x))<0 and
                        ((r-h)*(y-k)-(t-k)*(x-h))*((r-h)*(v-k)-(t-k)*(u-h))<0):
                        return True
    return False


def paving(polygon,z,seed=0,size=.23):
    rng = Random(seed)
    rand = rng.uniform
    m = Parts()
    border = list(map(tuple,polygon))
    if border[0]==border[-1]:
        border.pop()
    if _area(border)<0:
        border.reverse()
    m.flat(border,z-.012,.012,'GROUT')
    convex = all(_cross(border[i-2],border[i-1],p)>=0 for i,p in enumerate(border))
    regions = [border]
    if not convex:
        regions = []
        for tri in geometry.tessellate_polygon([[Vector(p) for p in border]]):
            q = [border[j] for j in tri]
            regions.append(q if _area(q)>0 else q[::-1])

    def paint(points,level,depth,color):
        p = [(x+c*u-s*v,y+s*u+c*v) for u,v in points]
        for region in regions:
            clipped = _clip(p,region)
            if len(clipped)<3 or abs(_area(clipped))<=1e-9:
                continue
            # A bent dab can cross one boundary several times. A single clipped
            # ring would then connect separate fragments with a zero-width strip.
            if any(sum(abs(_cross(a,b,q))<1e-8 for q in clipped)>2
                   for a,b in zip(region[-1:]+region,region)):
                for j in range(len(p)//2-1):
                    piece = _clip([p[j],p[j+1],p[-2-j],p[-1-j]],region)
                    if len(piece)>2 and abs(_area(piece))>1e-9:
                        m.flat(piece,level,depth,color)
            else:
                m.flat(clipped,level,depth,color)

    xs,ys = zip(*border)
    x0,x1 = min(xs)-size*.45,max(xs)+size*.45
    y0,y1 = min(ys)-size*.45,max(ys)+size*.45
    grid = {}
    cell = size*2
    count = int((x1-x0)*(y1-y0)/size**2)+1
    for attempt in range(count*115):
        x,y = rand(x0,x1),rand(y0,y1)
        i,j = int((x-x0)/cell),int((y-y0)/cell)
        gap = size*.094
        nearby = []
        blocked = False
        for a in range(i-1,i+2):
            for b in range(j-1,j+2):
                for ox,oy,r,outline in grid.get((a,b),()):
                    d2 = (x-ox)**2+(y-oy)**2
                    if d2 < (.33*size)**2:
                        blocked = True
                    elif d2 < (r+.95*size)**2:
                        nearby.append((sqrt(d2),r,outline))
        if blocked:
            continue
        angle = rand(0,pi)
        c,s = cos(angle),sin(angle)
        l = size*(rand(.46,.63) if attempt<count*8 else rand(.36,.52))
        w = l*rand(.45,.61)
        bend = rand(-.65,.65)
        taper = rand(-.55,.55)
        waist = rand(-.25,.38)
        # Cross sections share a curved spine. Vary both shoulders independently.
        sections = []
        for u in (-1,-.89,-.57,-.1,.35,.82,1):
            mid = bend*(1-u*u)+rand(-.07,.07)
            width = (1+taper*u)*(1-waist*(1-u*u))
            if abs(u)==1:
                width *= rand(.12,.69)
            sections.append((u*l,mid*w,width*w*rand(.84,1.10),width*w*rand(.82,1.08)))
        p = [(u,v-lo) for u,v,lo,hi in sections]
        p += [(u,v+hi) for u,v,lo,hi in reversed(sections)]
        outline = [(x+c*u-s*v,y+s*u+c*v) for u,v in p]
        radius = sqrt(max(u*u+v*v for u,v in p))
        if any(d<radius+r+gap and _too_close(outline,q,gap) for d,r,q in nearby):
            continue
        grid.setdefault((i,j),[]).append((x,y,radius,outline))
        color,ink = rng.choices([('YELLOW','ORANGE'),('PINK','RED'),('MAROON','ROSE')],
                                [45,30,25])[0]
        paint(p,z,.004,'STONE_'+color)
        for k,offset in enumerate((rand(-.39,-.12),rand(.12,.37))):
            # A pale wash surrounds a narrower trail of pigment.
            drift = rand(-.16,.16)
            for layer,radius in enumerate((rand(.24,.38),rand(.06,.19))):
                lower,upper = [],[]
                for u,v,lo,hi in sections:
                    f = offset+drift*u/l
                    width = radius*(1-.94*(u/l)**4)*rand(.42,1.10)
                    lower.append((u,v+(f-width)*(lo if f<width else hi)))
                    upper.append((u,v+(f+width)*(hi if f>-width else lo)))
                paint(lower+upper[::-1],z+.004+(2*k+layer)*.00005,.00006,
                      'STREAK_'+ink if layer else _wash(ink,color))
    return m.finish('Paving',0)


def traced_paving(area):
    """Build a surveyed paving patch in final world coordinates, including skew."""
    from paving_data import AREAS, STONES
    z, outline = AREAS[area]
    m = Parts()
    m.flat(outline,z-.012,.012,'GROUT')
    for poly,base,marks,views,inferred in STONES[area]:
        m.flat(poly,z,.004,'STONE_'+base)
        ink = {'YELLOW':'ORANGE','PINK':'RED','MAROON':'ROSE'}[base]
        for k,mark in enumerate(marks):
            m.flat(mark,z+.004+k*.00005,.00006,
                   _wash(ink,base) if inferred else 'STREAK_'+ink)
    return m.finish(area,0)
