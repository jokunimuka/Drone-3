# Общий набор для подробных моделей: формы, материалы с износом, запекание в картинки. Подключается: from kit import *
# Координаты в коде как в игре: y вверх, -z вперёд, метры. Каждая деталь приписана к части; части выходят в файл отдельными предметами.
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix
HERE=os.path.dirname(os.path.abspath(__file__)); SIZE=int(sys.argv[1]) if len(sys.argv)>1 else 4096; import time; import numpy as np
sin,cos,pi=math.sin,math.cos,math.pi
bpy.ops.wm.read_factory_settings(use_empty=True); SC=bpy.context.scene; COL=SC.collection
G=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))        # игра -> Blender
PARTS=[]                                                     # (объект, часть)
def mk(name,bm,mat,part='body',bev=.0005,smooth=35,seg=2):
    bmesh.ops.transform(bm,matrix=G,verts=bm.verts); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); COL.objects.link(o); me.materials.append(M[mat]); me.shade_smooth()
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=seg; m.limit_method='ANGLE'; m.angle_limit=math.radians(smooth); m.harden_normals=True
    PARTS.append((o,part)); return o
def catmull(P,k):
    out=[]
    for i in range(len(P)-1):
        a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
        for j in range(k):
            t=j/k; out.append(tuple(.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t*t+(3*b[q]-a[q]-3*c[q]+d[q])*t**3) for q in range(len(b))))
    return out+[tuple(P[-1])]
def loft(R,cap=True):
    bm=bmesh.new(); V=[[bm.verts.new(p) for p in r] for r in R]; n=len(V[0])
    for a,b in zip(V,V[1:]):
        for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    if cap: bm.faces.new(V[0]); bm.faces.new(V[-1])
    return bm
def oval(z,y,a,b,e,n): return [Vector((a*math.copysign(abs(cos(t))**(2/e),cos(t)),y+b*math.copysign(abs(sin(t))**(2/e),sin(t)),z)) for t in [(i+.5)*2*pi/n for i in range(n)]]
def lathe(P,n=32,T=None,f=None):                             # P: (радиус, вдоль оси y); f(i) множитель радиуса для накатки
    bm=bmesh.new(); R=[[bm.verts.new((r*(f(i) if f else 1)*cos(i*2*pi/n),y,r*(f(i) if f else 1)*sin(i*2*pi/n))) for i in range(n)] if r>1e-6 else [bm.verts.new((0,y,0))] for r,y in P]
    for a,b in zip(R,R[1:]):
        for i in range(n):
            u=[]
            for v in (a[i%len(a)],a[(i+1)%len(a)],b[(i+1)%len(b)],b[i%len(b)]):
                if v not in u: u.append(v)
            if len(u)>2: bm.faces.new(u)
    if T: bmesh.ops.transform(bm,matrix=T,verts=bm.verts)
    return bm
def axis(p,d): return Matrix.Translation(p)@Vector(d).to_track_quat('Y','X').to_matrix().to_4x4()
def cyl(a,b,r,n=24,ch=0):
    a,b=Vector(a),Vector(b); L=(b-a).length; return lathe([(0,0),(r-ch,0),(r,ch),(r,L-ch),(r-ch,L),(0,L)] if ch else [(0,0),(r,0),(r,L),(0,L)],n,axis(a,b-a))
def box(x,y,z,w,h,l,rot=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.transform(bm,matrix=Matrix.Translation((x,y,z))@(rot or Matrix())@Matrix.Diagonal((w,h,l,1)),verts=bm.verts); return bm
def prism(pts,x0,x1):                                         # контур (z,y), выдавленный поперёк
    bm=bmesh.new(); a=[bm.verts.new((x0,y,z)) for z,y in pts]; b=[bm.verts.new((x1,y,z)) for z,y in pts]; n=len(pts); bm.faces.new(a); bm.faces.new(b)
    for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
    return bm
def sweep(P,w,h,k=6):                                         # полоса w x h по линии (z,y)
    C=catmull(P,k); R=[]
    for i,c in enumerate(C):
        t=(Vector(C[min(i+1,len(C)-1)][:2])-Vector(C[max(i-1,0)][:2])).normalized(); nz,ny=-t.y,t.x; W=c[2] if len(c)>2 else w; H=c[3] if len(c)>3 else h
        R.append([Vector((x*W/2*q,c[1]+ny*s*H/2*r,c[0]+nz*s*H/2*r)) for x,s,q,r in((-1,-1,.72,1),(1,-1,.72,1),(1,-1,1,.45),(1,1,1,.45),(1,1,.72,1),(-1,1,.72,1),(-1,1,1,.45),(-1,-1,1,.45))])
    return loft(R)
def arch(x0,x1,y,z,r0,r1,a0=-.12,n=28):                       # полукруглый обод над колесом: от x0 до x1, радиусы r0..r1
    P=[(a0+(pi-2*a0)*i/n) for i in range(n+1)]; return loft([[Vector((x,y+r*sin(a),z+r*cos(a))) for x,r in((x0,r0),(x1,r0),(x1,r1),(x0,r1))] for a in P])
def cut(o,bm):
    bmesh.ops.transform(bm,matrix=G,verts=bm.verts); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('cut'); bm.to_mesh(me); bm.free(); c=bpy.data.objects.new('cut',me); COL.objects.link(c); c.hide_render=True
    m=o.modifiers.new('c','BOOLEAN'); m.object=c; m.operation='DIFFERENCE'; m.solver='EXACT'; o.modifiers.move(len(o.modifiers)-1,0); CUT.append(c)
CUT=[]
# ---------- материалы: у каждого три выхода (цвет, шероховатость+металл, рельеф), их запекаем ----------
M={}; OUT={}
class Nodes:
    def __init__(s,name): s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear(); s.geo=s.n('NewGeometry'); s.pos=s.geo.outputs['Position']
    def n(s,k,**kw):
        q=s.t.nodes.new('ShaderNode'+k)
        for a,v in kw.items(): setattr(q,a,v)
        return q
    def put(s,sock,v):
        if isinstance(v,(int,float)): sock.default_value=v
        elif isinstance(v,tuple): sock.default_value=(*v,1) if len(sock.default_value)==4 else v
        else: s.t.links.new(v,sock)
    def math(s,op,a,b=0,c=0,cl=False):
        q=s.n('Math',operation=op,use_clamp=cl); s.put(q.inputs[0],a); s.put(q.inputs[1],b); s.put(q.inputs[2],c); return q.outputs[0]
    def step(s,a,lo,hi): q=s.n('MapRange',interpolation_type='SMOOTHSTEP'); s.put(q.inputs[0],a); s.put(q.inputs[1],lo); s.put(q.inputs[2],hi); return q.outputs[0]
    def noise(s,scale,detail=4,rough=.55,st=(1,1,1),rot=(0,0,0),off=0,dist=0):
        m=s.n('Mapping'); s.put(m.inputs['Vector'],s.pos); m.inputs['Scale'].default_value=st; m.inputs['Rotation'].default_value=rot; m.inputs['Location'].default_value=(off,off*1.7,off*.6)
        q=s.n('TexNoise'); s.put(q.inputs['Vector'],m.outputs[0]); q.inputs['Scale'].default_value=scale; q.inputs['Detail'].default_value=detail; q.inputs['Roughness'].default_value=rough; q.inputs['Distortion'].default_value=dist; return q.outputs[0]
    def mix(s,f,a,b):
        q=s.n('Mix',data_type='RGBA'); s.put(q.inputs[0],f); s.put(q.inputs[6],a); s.put(q.inputs[7],b); return q.outputs[2]
    def edge(s,r,lo,hi):                                      # выступающие рёбра: насколько скругление отклоняет нормаль
        b=s.n('Bevel',samples=6); b.inputs[0].default_value=r; d=s.n('VectorMath',operation='DOT_PRODUCT'); s.t.links.new(b.outputs[0],d.inputs[0]); s.t.links.new(s.geo.outputs['Normal'],d.inputs[1]); a=s.n('AmbientOcclusion',samples=6,inside=True); a.inputs['Distance'].default_value=r*3
        return s.math('MULTIPLY',s.step(s.math('SUBTRACT',1,d.outputs['Value']),lo,hi),s.step(a.outputs['AO'],.98,.72))
    def cavity(s,d,lo=.35,hi=.95): a=s.n('AmbientOcclusion',samples=8); a.inputs['Distance'].default_value=d; return s.step(a.outputs['AO'],hi,lo)
    def scratches(s,seed=0,k=1):
        o=0
        for i,(r,sc,th) in enumerate(((.25,95,.665),(-.6,120,.68),(1.25,80,.69),(.05,160,.67))):
            q=s.step(s.noise(sc/k,1.5,.5,(1,.055,1),(r,r*.7,r*.4),seed+i*3.1),th,th+.035); o=s.math('MAXIMUM',o,q) if i else q
        return s.math('MULTIPLY',o,s.step(s.noise(14/k,3,.6,off=seed+9),.42,.62))
    def done(s,name,col,rough,metal,h,dist=.0004,soft=.0006):
        e=s.n('Emission'); q=s.n('OutputMaterial'); s.t.links.new(e.outputs[0],q.inputs[0]); c=s.n('CombineColor'); s.put(c.inputs[1],rough); s.put(c.inputs[2],metal); c.inputs[0].default_value=1
        w=s.n('Bevel',samples=6); w.inputs[0].default_value=soft; b=s.n('Bump'); s.put(b.inputs['Height'],h); b.inputs['Distance'].default_value=dist; s.t.links.new(w.outputs[0],b.inputs['Normal']); p=s.n('BsdfPrincipled'); s.t.links.new(b.outputs[0],p.inputs['Normal'])
        cn=s.n('RGB'); cn.outputs[0].default_value=(*col,1) if isinstance(col,tuple) else (0,0,0,1); M[name]=s.m; OUT[name]=dict(t=s.t,e=e,q=q,p=p,col=cn.outputs[0] if isinstance(col,tuple) else col,orm=c.outputs[0])
def steel(name,base,seed,wear=1.0,rough=.42):                 # воронёная сталь: рёбра стёрты до металла, царапины, пыль в углах
    s=Nodes(name); n=s.noise(38,6,.62,off=seed); big=s.noise(9,4,.6,off=seed+4); e=s.edge(.0016,.004,.05)
    w=s.step(s.math('ADD',s.math('MULTIPLY',e,.42*wear),s.math('MULTIPLY',s.math('ADD',s.math('MULTIPLY',n,.6),s.math('MULTIPLY',big,.4)),.66)),.735,.80); sc=s.scratches(seed); chip=s.step(s.math('ADD',s.math('MULTIPLY',s.edge(.0045,.002,.05),.35*wear),s.math('MULTIPLY',s.noise(70,5,.65,off=seed+7),.62)),.655,.675)
    bare=s.math('MAXIMUM',s.math('MAXIMUM',w,s.math('MULTIPLY',sc,.36)),chip); thin=s.math('MULTIPLY',s.step(s.math('ADD',s.math('MULTIPLY',s.edge(.007,.0,.06),.4),s.math('MULTIPLY',big,.5)),.33,.62),.5)
    blue=s.mix(s.step(big,.35,.7),tuple(x*.75 for x in base),tuple(x*1.35 for x in base)); blue=s.mix(thin,blue,(.070,.066,.062)); c=s.mix(bare,blue,(.36,.345,.325)); dust=s.math('MULTIPLY',s.cavity(.006),s.step(n,.38,.66)); c=s.mix(s.math('MULTIPLY',dust,.55),c,(.075,.055,.035))
    r=s.math('ADD',rough-.10,s.math('MULTIPLY',s.noise(26,6,.65,off=seed+2),.22)); r=s.math('ADD',s.math('SUBTRACT',r,s.math('MULTIPLY',bare,.10)),s.math('MULTIPLY',dust,.4),cl=True); m=s.math('SUBTRACT',1,s.math('MULTIPLY',dust,.7))
    s.done(name,c,r,m,s.math('ADD',s.math('MULTIPLY',s.math('ADD',s.math('MULTIPLY',sc,.5),chip),-.35),s.math('MULTIPLY',s.noise(900,2,.5,off=seed),.10)),.00016)
steel('blued',(.036,.035,.035),1,1.0,.47); steel('barrel',(.028,.0275,.028),21,.85,.38); steel('small',(.031,.030,.030),41,.95,.44)
s=Nodes('bright'); n=s.noise(60,5); sc=s.scratches(5); s.done('bright',s.mix(s.step(n,.35,.7),(.17,.165,.158),(.30,.29,.275)),s.math('ADD',.24,s.math('MULTIPLY',n,.24)),1.0,s.math('MULTIPLY',sc,-1),.00012)
# орех: слои дерева считаются в объёме, поэтому рисунок не рвётся на изгибах
s=Nodes('walnut'); mp=s.n('Mapping'); s.put(mp.inputs['Vector'],s.pos); mp.inputs['Rotation'].default_value=(.09,.0,.06); mp.inputs['Location'].default_value=(.031,0,.085); mp.inputs['Scale'].default_value=(1,.13,1)
warp=s.n('TexNoise'); s.t.links.new(mp.outputs[0],warp.inputs['Vector']); warp.inputs['Scale'].default_value=17; warp.inputs['Detail'].default_value=5; wm=s.n('Mix',data_type='RGBA',blend_type='LINEAR_LIGHT'); wm.inputs[0].default_value=.028; s.t.links.new(mp.outputs[0],wm.inputs[6]); s.t.links.new(warp.outputs['Color'],wm.inputs[7])
wv=s.n('TexWave',wave_type='RINGS',rings_direction='Y',wave_profile='SAW'); s.t.links.new(wm.outputs[2],wv.inputs['Vector']); wv.inputs['Scale'].default_value=38; wv.inputs['Distortion'].default_value=2.2; wv.inputs['Detail'].default_value=3; wv.inputs['Detail Scale'].default_value=1.4
ring=wv.outputs['Fac']; fine=s.noise(420,4,.6,(1,.035,1),(.03,0,.02)); pore=s.step(s.noise(900,2,.5,(1,.03,1),(.03,0,.02),3),.60,.70); fig=s.noise(20,4,.6,(1,.25,1),off=7)
c=s.mix(ring,(.300,.105,.034),(.105,.030,.0095)); c=s.mix(s.math('MULTIPLY',s.step(fig,.4,.68),.62),c,(.045,.013,.006)); c=s.mix(s.math('MULTIPLY',s.step(fine,.42,.66),.55),c,(.045,.017,.008)); c=s.mix(s.math('MULTIPLY',pore,.7),c,(.016,.007,.004))
e=s.edge(.0022,.004,.06); n=s.noise(45,5,.6,off=11); wear=s.step(s.math('ADD',s.math('MULTIPLY',e,.6),s.math('MULTIPLY',n,.6)),.52,.72); sc=s.scratches(31); wear=s.math('MAXIMUM',wear,s.math('MULTIPLY',sc,.6)); c=s.mix(s.math('MULTIPLY',wear,.62),c,(.40,.19,.080)); dirt=s.cavity(.005); c=s.mix(s.math('MULTIPLY',dirt,.65),c,(.014,.008,.005))
xyz=s.n('SeparateXYZ'); s.put(xyz.inputs[0],s.pos); Z=s.math('MULTIPLY',xyz.outputs[1],-1); Y=xyz.outputs[2]; u1=s.math('ADD',Z,s.math('MULTIPLY',Y,.62)); u2=s.math('SUBTRACT',Z,s.math('MULTIPLY',Y,.62)); tri=lambda u: s.math('ABSOLUTE',s.math('SUBTRACT',s.math('FRACT',s.math('MULTIPLY',u,520)),.5))
dia=s.math('MINIMUM',s.step(tri(u1),.0,.34),s.step(tri(u2),.0,.34)); cz=s.math('SUBTRACT',Z,.1390); cy=s.math('ADD',Y,.0480); lz=s.math('ADD',s.math('MULTIPLY',cz,.82),s.math('MULTIPLY',cy,.57)); ly=s.math('SUBTRACT',s.math('MULTIPLY',cy,.82),s.math('MULTIPLY',cz,.57))
rad=s.math('ADD',s.math('POWER',s.math('ABSOLUTE',s.math('DIVIDE',lz,.0185)),3.2),s.math('POWER',s.math('ABSOLUTE',s.math('DIVIDE',ly,.0330)),3.2)); inn=s.step(rad,.93,.88); rim=s.math('MULTIPLY',s.step(rad,1.16,1.10),s.step(rad,.90,.95)); chk=s.math('SUBTRACT',s.math('MULTIPLY',inn,s.math('SUBTRACT',dia,1)),s.math('MULTIPLY',rim,.8))
c=s.mix(s.math('MULTIPLY',s.math('MULTIPLY',chk,-1),.62),c,(.022,.009,.004))
dent=s.step(s.noise(55,2,.5,off=17),.70,.78); r=s.math('ADD',s.math('ADD',.20,s.math('MULTIPLY',s.noise(24,5,.6,off=3),.22)),s.math('ADD',s.math('MULTIPLY',wear,.25),s.math('MULTIPLY',pore,.15)),cl=True)
s.done('walnut',c,r,0.0,s.math('SUBTRACT',s.math('ADD',s.math('MULTIPLY',chk,1.6),s.math('MULTIPLY',s.math('ADD',s.math('MULTIPLY',pore,.16),s.math('MULTIPLY',sc,.35)),-1)),s.math('MULTIPLY',dent,.6)),.00028,.0008)
def soft(name,a,b,rough,sc,h,seed,scale=700,edge=.25):
    s=Nodes(name); n=s.noise(32,5,.6,off=seed); d=s.math('MULTIPLY',s.cavity(.005),.6); e=s.math('MULTIPLY',s.step(s.math('ADD',s.math('MULTIPLY',s.edge(.0014,.004,.05),.6),s.math('MULTIPLY',n,.6)),.5,.75),edge); c=s.mix(s.step(n,.35,.7),a,b); c=s.mix(e,c,tuple(min(1,x*3+.05) for x in b)); c=s.mix(d,c,(.05,.038,.026))
    k=s.scratches(seed); s.done(name,c,s.math('ADD',rough-.08,s.math('ADD',s.math('MULTIPLY',n,.18),s.math('MULTIPLY',k,.15)),cl=True),0.0,s.math('ADD',s.math('MULTIPLY',s.noise(scale,2,.5,sc,off=seed),h),s.math('MULTIPLY',k,-.3)),.00022)
soft('rubber',(.012,.012,.012),(.022,.021,.020),.82,(1,1,1),.5,51); soft('nylon',(.010,.0105,.010),(.022,.023,.021),.80,(1,.2,1),1.2,61,1500); soft('hull',(.30,.012,.009),(.42,.022,.014),.40,(1,1,.04),.25,71,900,.12); soft('spacer',(.008,.008,.009),(.015,.015,.016),.35,(1,1,1),.1,81)
s=Nodes('brass'); n=s.noise(80,5,.6,off=91); d=s.cavity(.003); c=s.mix(s.step(n,.35,.7),(.52,.31,.095),(.66,.43,.15)); s.done('brass',s.mix(s.math('MULTIPLY',d,.6),c,(.12,.06,.02)),s.math('ADD',.22,s.math('MULTIPLY',n,.25)),1.0,s.math('MULTIPLY',s.scratches(93),-1),.00010)
s=Nodes('void'); s.done('void',(.004,.004,.004),.9,0.0,0.0)
def paint(name,a,b,seed=1,k=10,rough=.62,wear=1.0,rust=.5,dust=(.21,.165,.105),dusty=.6,low=None): # крашеный металл техники: сколы до грунта и ржавчины, потёки, пыль снизу. k: во сколько раз крупнее оружия
    s=Nodes(name); n=s.noise(38/k,6,.62,off=seed); big=s.noise(6/k,4,.6,off=seed+4); fine=s.noise(160/k,5,.65,off=seed+7); e=s.edge(.0016*k,.004,.06); e2=s.edge(.005*k,.002,.06)
    c=s.mix(s.step(big,.32,.7),a,b); c=s.mix(s.math('MULTIPLY',s.step(n,.4,.75),.35),c,tuple(x*1.5+.01 for x in b))
    st=s.step(s.noise(26/k,4,.6,(1,1,.06),off=seed+3),.50,.72); c=s.mix(s.math('MULTIPLY',st,.42),c,tuple(x*.42 for x in a))
    chip=s.step(s.math('ADD',s.math('MULTIPLY',e2,.34*wear),s.math('MULTIPLY',fine,.62)),.655,.68); rim=s.step(s.math('ADD',s.math('MULTIPLY',e2,.34*wear),s.math('MULTIPLY',fine,.62)),.63,.66); thin=s.math('MULTIPLY',s.step(s.math('ADD',s.math('MULTIPLY',e,.4*wear),s.math('MULTIPLY',n,.5)),.42,.62),.55); sc=s.scratches(seed,k*.7)
    c=s.mix(thin,c,tuple(min(1,x*1.9+.03) for x in b)); c=s.mix(s.math('MULTIPLY',sc,.10),c,tuple(min(1,x*1.8+.03) for x in b)); c=s.mix(rim,c,tuple(x*.6 for x in a)); c=s.mix(chip,c,s.mix(s.step(n,.4,.6),(.085,.080,.075),(.115*rust+.03,.045*rust+.03,.020)))
    cav=s.cavity(.006*k,.3,.95); d=s.math('MULTIPLY',s.math('MAXIMUM',cav,s.step(s.math('ADD',big,s.math('MULTIPLY',n,.4)),.62,.95)),dusty)
    if low is not None:                                       # грязь поднимается от колёс: low=(высота начала, высота конца)
        xyz=s.n('SeparateXYZ'); s.put(xyz.inputs[0],s.pos); d=s.math('MAXIMUM',d,s.math('MULTIPLY',s.step(s.math('ADD',xyz.outputs[2],s.math('MULTIPLY',s.math('SUBTRACT',n,.5),.7)),low[1],low[0]),.85))
    up=s.n('SeparateXYZ'); s.put(up.inputs[0],s.geo.outputs['Normal']); d=s.math('MAXIMUM',d,s.math('MULTIPLY',s.step(up.outputs[2],.55,.98),s.math('MULTIPLY',s.step(n,.3,.62),dusty*.75)))
    c=s.mix(d,c,dust); r=s.math('ADD',rough-.12,s.math('ADD',s.math('MULTIPLY',n,.24),s.math('MULTIPLY',d,.35)),cl=True); m=s.math('MULTIPLY',s.math('MULTIPLY',chip,.6),s.math('SUBTRACT',1,d))
    s.done(name,c,r,m,s.math('ADD',s.math('MULTIPLY',rim,-.6),s.math('MULTIPLY',s.noise(300/k,3,.6,off=seed),.35)),.00016*k,.0008*k)
def plain(name,a,b,rough,seed=1,k=10,metal=0.0,scale=30,bump=.3,st=(1,1,1),dirt=(.09,.07,.045),dirty=.6): # гладкое или тканое, без сколов
    s=Nodes(name); n=s.noise(scale/k*3,6,.62,st,off=seed); d=s.math('MULTIPLY',s.cavity(.006*k),dirty); c=s.mix(s.step(n,.3,.72),a,b); c=s.mix(d,c,dirt); s.done(name,c,s.math('ADD',rough-.1,s.math('ADD',s.math('MULTIPLY',n,.2),s.math('MULTIPLY',d,.3)),cl=True),metal,s.math('MULTIPLY',s.noise(scale/k*14,3,.6,st,off=seed),bump),.0002*k,.0008*k)
def photo(name,files,size,tint=(1,1,1),rough=None,seed=1,dirt=(.09,.07,.045),dirty=.5,k=10,rot=0):       # фотография, положенная с трёх сторон. files: цвет, рельеф (png высоты или нормаль не нужна)
    s=Nodes(name); mp=s.n('Mapping'); s.put(mp.inputs['Vector'],s.pos); mp.inputs['Scale'].default_value=(1/size,)*3; mp.inputs['Rotation'].default_value=(0,0,0) if not rot else rot
    def im(f,data):
        q=s.n('TexImage',projection='BOX',projection_blend=.25); q.image=bpy.data.images.load(f,check_existing=True); q.image.colorspace_settings.name='Non-Color' if data else 'sRGB'; s.t.links.new(mp.outputs[0],q.inputs[0]); return q.outputs[0]
    c=im(files[0],False); t=s.n('Mix',data_type='RGBA',blend_type='MULTIPLY'); t.inputs[0].default_value=1; s.put(t.inputs[6],c); s.put(t.inputs[7],tint); n=s.noise(8/k,4,.6,off=seed); c=s.mix(s.math('MULTIPLY',s.step(n,.45,.8),.35),t.outputs[2],tuple(x*.35 for x in tint) if 0 else dirt); d=s.math('MULTIPLY',s.cavity(.006*k),dirty); c=s.mix(d,c,dirt)
    h=im(files[1],True) if len(files)>1 else s.n('Value').outputs[0]; s.done(name,c,.85 if rough is None else rough,0.0,h,.0012*k,.0006*k)
def look(pre,cams,res=1100,smp=12):                          # быстрый взгляд без запекания. cams: [(откуда),(куда),угол] в координатах игры
    for w in OUT.values(): w['t'].links.new(w['p'].outputs[0],w['q'].inputs[0]); w['t'].links.new(w['col'],w['p'].inputs['Base Color']); w['p'].inputs['Roughness'].default_value=.6
    for c in CUT: c.hide_render=True
    for o,p in PARTS:
        if 'glass' in p or p!=os.environ.get('PART',p): o.hide_render=True
    SC.render.engine='CYCLES'; SC.cycles.samples=smp; SC.cycles.use_denoising=True; SC.render.resolution_x=res; SC.render.resolution_y=int(res*.5625); w=bpy.data.worlds.new('w'); SC.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.70,.82,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
    l=bpy.data.lights.new('s','SUN'); l.energy=3.6; l.color=(1,.92,.8); o=bpy.data.objects.new('s',l); o.rotation_euler=(.75,.35,.6); COL.objects.link(o); c=bpy.data.cameras.new('c'); c.clip_start=.01; o=bpy.data.objects.new('c',c); COL.objects.link(o); SC.camera=o
    for i,(a,b,f) in enumerate(cams): a,b=G@Vector(a),G@Vector(b); o.location=a; o.rotation_euler=(b-a).to_track_quat('-Z','Y').to_euler(); c.angle=math.radians(f); SC.render.filepath=f'{pre}{i}.png'; bpy.ops.render.render(write_still=True)
# ---------- собрать, развернуть, запечь ----------
def finish(out,main,size=None,off={},q=85,uvk={},ao=32,save=None,margin=.0012,samples=6,weld=None):       # off: куда отодвинуть часть на время запекания, uvk: во сколько раз крупнее её кусок картинки
    if os.environ.get('LOOK'): import json; return look(os.environ['LOOK'],json.loads(os.environ['CAMS']))
    PARTS[:]=[(o,main if p=='body' else p) for o,p in PARTS]; S=size or SIZE; dg=bpy.context.evaluated_depsgraph_get(); names=[]; [names.append(p) for _,p in PARTS if p not in names]
    for o,p in PARTS:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; me.transform(o.matrix_world); o.matrix_world=Matrix(); a=me.attributes.new('part','INT','FACE'); a.data.foreach_set('value',[names.index(p)]*len(me.polygons))
        if p in off: me.transform(Matrix.Translation(G@Vector(off[p])))
    for c in CUT: bpy.data.objects.remove(c)
    bpy.ops.object.select_all(action='DESELECT')
    for o,p in PARTS: o.select_set(True)
    O=PARTS[0][0]; bpy.context.view_layer.objects.active=O; bpy.ops.object.join(); O.name=names[0]
    while O.data.uv_layers: O.data.uv_layers.remove(O.data.uv_layers[0])
    O.data.uv_layers.new(name='UVMap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.0,area_weight=.3); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    pi_=np.empty(len(O.data.polygons),'i4'); O.data.attributes['part'].data.foreach_get('value',pi_)
    if uvk:
        lt=np.empty(len(O.data.polygons),'i4'); O.data.polygons.foreach_get('loop_total',lt); k=np.repeat(np.array([uvk.get(n,1) for n in names],'f4')[pi_],lt); uv=np.empty(len(k)*2,'f4'); L=O.data.uv_layers[0].data; L.foreach_get('uv',uv); uv*=np.repeat(k,2); L.foreach_set('uv',uv)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=margin,rotate=True,scale=True,shape_method='AABB' if len(O.data.polygons)>60000 else 'CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    print(out,'треугольников',sum(len(p.vertices)-2 for p in O.data.polygons),names,flush=True)
    SC.render.engine='CYCLES'; SC.cycles.device='CPU'; SC.cycles.use_denoising=False; SC.render.bake.margin=6; SC.render.bake.use_clear=True
    def bake(name,kind,smp,color,k=1):
        im=bpy.data.images.new(name,S//k,S//k,alpha=False); im.colorspace_settings.name='sRGB' if color else 'Non-Color'; im.generated_color=(.5,.5,1,1) if kind=='NORMAL' else (0,0,0,1); SC.cycles.samples=smp
        for w in OUT.values():
            t=w['t']; x=t.nodes.new('ShaderNodeTexImage'); x.image=im; x.select=True; t.nodes.active=x
            if kind=='EMIT': t.links.new(w['e'].outputs[0],w['q'].inputs[0]); t.links.new(w['col' if color else 'orm'],w['e'].inputs[0])
            else: t.links.new(w['p'].outputs[0],w['q'].inputs[0])
        t0=time.time(); bpy.ops.object.bake(type=kind); print(name,round(time.time()-t0),'с',flush=True); return im
    C=bake('color','EMIT',samples,True); MR=bake('orm','EMIT',max(2,samples-2),False); NM=bake('normal','NORMAL',samples,False); AO=bake('ao','AO',ao,False,4); AO.scale(S,S)
    a=np.empty(S*S*4,'f4'); b=a.copy(); MR.pixels.foreach_get(a); AO.pixels.foreach_get(b); a[0::4]=b[0::4]; MR.pixels.foreach_set(a); MR.update()
    m=bpy.data.materials.new(names[0]); m.use_nodes=True; t=m.node_tree; p=[x for x in t.nodes if x.type=='BSDF_PRINCIPLED'][0]
    def img(im): im.pack(); x=t.nodes.new('ShaderNodeTexImage'); x.image=im; return x.outputs[0]
    t.links.new(img(C),p.inputs['Base Color']); x=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(img(MR),x.inputs[0]); t.links.new(x.outputs[1],p.inputs['Roughness']); t.links.new(x.outputs[2],p.inputs['Metallic']); n=t.nodes.new('ShaderNodeNormalMap'); t.links.new(img(NM),n.inputs['Color']); t.links.new(n.outputs[0],p.inputs['Normal'])
    g=bpy.data.node_groups.new('glTF Material Output','ShaderNodeTree'); g.interface.new_socket('Occlusion',in_out='INPUT',socket_type='NodeSocketFloat'); w=t.nodes.new('ShaderNodeGroup'); w.node_tree=g; t.links.new(x.outputs[0],w.inputs[0])
    O.data.materials.clear(); O.data.materials.append(m); O.data.polygons.foreach_set('material_index',[0]*len(O.data.polygons)); O.data.attributes.remove(O.data.attributes['part']); obs=[]
    for i,nm in enumerate(names):
        o=O.copy(); o.data=O.data.copy(); COL.objects.link(o); bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[j] for j in np.where(pi_!=i)[0]],context='FACES'); bm.to_mesh(o.data); bm.free()
        if nm in off: o.data.transform(Matrix.Translation(-(G@Vector(off[nm]))))
        obs.append((o,nm))
    bpy.data.objects.remove(O)
    for o,nm in obs: o.name=nm; o.data.name=nm
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o,_ in obs]
    f=os.path.join(HERE,'..','assets',out); bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',use_selection=True,export_image_format='WEBP',export_image_quality=q,export_tangents=False,export_animations=False); print(os.path.getsize(f)//1024,'КБ',flush=True)
    if save: bpy.ops.wm.save_as_mainfile(filepath=save,compress=True)
