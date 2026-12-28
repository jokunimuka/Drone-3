# Подробный помповый дробовик, сделанный только в Blender: форма, материалы с износом, запекание в картинки.
# Запуск: python shotgun.py [размер картинки] (нужны bpy, numpy) -> ../assets/shotgun_blender.glb и shotgun.blend
# Координаты в коде как в игре: y вверх, -z вперёд, метры. Объекты: shotgun и pump (цевьё с тягами, ездит по +z).
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix
HERE=os.path.dirname(os.path.abspath(__file__)); SIZE=int(sys.argv[1]) if len(sys.argv)>1 else 4096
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
    def scratches(s,seed=0):
        o=0
        for i,(r,sc,th) in enumerate(((.25,95,.665),(-.6,120,.68),(1.25,80,.69),(.05,160,.67))):
            q=s.step(s.noise(sc,1.5,.5,(1,.055,1),(r,r*.7,r*.4),seed+i*3.1),th,th+.035); o=s.math('MAXIMUM',o,q) if i else q
        return s.math('MULTIPLY',o,s.step(s.noise(14,3,.6,off=seed+9),.42,.62))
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
# ---------- форма ----------
X=Vector((1,0,0)); BY,TY=.0140,-.0165                         # высота ствола и трубки магазина
rec=catmull([(-.030,.0345),(.020,.0345),(.048,.0318),(.070,.0235),(.0865,.0125)],5)
o=mk('receiver',prism([(-.150,-.0345),(-.150,.0345)]+rec+[(.0865,-.0300),(.0780,-.0365),(-.1430,-.0365)],-.0205,.0205),'blued',bev=.0074,smooth=28,seg=6)
cut(o,box(.0210,.0090,-.0690,.0250,.0225,.0700)); cut(o,box(0,-.0400,-.0800,.0235,.0260,.0720))
mk('bolt',loft([oval(z,.0095,.0165,.0145,3.2,28) for z in(-.110,-.020)]),'bright',bev=0); mk('boltcut',box(.0166,.0135,-.056,.0012,.0036,.0420),'small',bev=.0003); mk('lifter',prism([(-.116,-.0300),(-.050,-.0330),(-.047,-.0300),(-.112,-.0268)],-.0100,.0100),'bright',bev=.0010,smooth=30)
mk('barrel',lathe([(.0148,0),(.0148,.010),(.0136,.016),(.0128,.12),(.0119,.36),(.0116,.527),(.0116,.5345),(.0108,.5362),(.0098,.5366),(.0094,.5352),(.0094,.40),(0,.40)],40,axis((0,BY,-.1500),(0,0,-1))),'barrel',bev=0)
mk('bore',cyl((0,BY,-.560),(0,BY,-.552),.0093,20),'void',bev=0)
mk('rib',box(0,.0312,-.4170,.0074,.0021,.5330),'barrel',bev=.0003,seg=1)
for i in range(13): z=-.1620-i*.0424; mk('post',prism([(z,.0235),(z,.0305),(z-.0085,.0305),(z-.0070,.0235)],-.0027,.0027),'barrel',bev=.0004,seg=1)
for i in range(88): mk('tooth',prism([(-.156-i*.0060,.0321),(-.1572-i*.0060,.0327),(-.1604-i*.0060,.0321)],-.0030,.0030),'barrel',bev=0)
mk('bead',lathe([(0,-.0022),(.0013,-.0018),(.0021,-.0008),(.0023,0),(.0021,.0010),(.0013,.0018),(0,.0022)],16,axis((0,.0352,-.6790),(0,1,0))),'brass',bev=0); mk('beadpost',cyl((0,.0315,-.679),(0,.0342,-.679),.0011,10),'small',bev=0)
mk('tube',cyl((0,TY,-.145),(0,TY,-.600),.0130,36),'barrel',bev=0)
kn=lambda i:1.028 if i%2 else 1
mk('cap',lathe([(.0132,-.001),(.0152,0),(.0152,.0024),(.0140,.0030),(.0140,.0040)],72,axis((0,TY,-.5980),(0,0,-1))),'small',bev=0); mk('capk',lathe([(.0136,.0040),(.0149,.0046),(.0149,.0170),(.0138,.0178)],96,axis((0,TY,-.5980),(0,0,-1)),kn),'small',bev=0); mk('cape',lathe([(.0140,.0174),(.0140,.0200),(.0120,.0222),(.0062,.0230),(.0055,.0250),(.0040,.0262),(0,.0264)],36,axis((0,TY,-.5980),(0,0,-1))),'small',bev=0)
ring=[]                                                       # хомут, который держит ствол и магазин вместе
for t in range(24): a=t*pi/23; ring.append((.0158*cos(a),BY+.0155*sin(a)))
for t in range(24): a=pi+t*pi/23; ring.append((.0166*cos(a),TY+.0163*sin(a)))
bm=bmesh.new(); A=[bm.verts.new((x,y,-.5600)) for x,y in ring]; B_=[bm.verts.new((x,y,-.5740)) for x,y in ring]; bm.faces.new(A); bm.faces.new(B_)
for i in range(len(ring)): bm.faces.new((A[i],A[(i+1)%len(ring)],B_[(i+1)%len(ring)],B_[i]))
mk('clamp',bm,'small',bev=.0009,smooth=40); mk('clampscrew',cyl((-.0178,-.0012,-.567),(.0178,-.0012,-.567),.0030,20,.0006),'small',bev=0)
# спуск, скоба, штифты, винты
mk('plate',prism([(-.044,-.0355),(-.040,-.0410),(.050,-.0410),(.062,-.0350)],-.0088,.0088),'small',bev=.0012,smooth=30)
mk('guard',sweep([(-.041,-.0385,.0130,.0042),(-.0400,-.0500,.0120,.0034),(-.0310,-.0640,.0112,.0032),(-.0110,-.0705,.0112,.0032),(.0120,-.0700,.0112,.0032),(.0310,-.0620,.0116,.0034),(.0395,-.0490,.0124,.0036),(.0440,-.0385,.0135,.0044)],.012,.003,6),'small',bev=0,smooth=50)
mk('trigger',sweep([(.0075,-.0390,.0072,.0076),(.0088,-.0465,.0070,.0058),(.0066,-.0545,.0068,.0046),(.0018,-.0605,.0064,.0036),(-.0022,-.0625,.0060,.0026)],.007,.004,5),'bright',bev=0)
mk('safety',cyl((-.0106,-.0372,.0300),(.0106,-.0372,.0300),.0036,20,.0006),'bright',bev=0)
for z,y,r in((-.1330,-.0230,.0030),(.0560,-.0220,.0030),(.0360,-.0250,.0021),(-.0060,-.0255,.0021)):
    for q in(-1,1):
        s_=mk('pin',lathe([(0,.0009),(r-.0005,.0009),(r,.0004),(r,-.002),(0,-.002)],24,axis((q*.0205,y,z),(q,0,0))),'bright' if r<.0025 else 'small',bev=0)
        if r>.0025: cut(s_,box(q*.0215,y,z,.0016,.0009,.0080,Matrix.Rotation(.5*q+z*9,4,'X')))
# цевьё
R=[(-.2630,.0185,.0185,2.4),(-.2645,.0212,.0214,2.6),(-.2680,.0228,.0232,2.8),(-.2790,.0234,.0240,2.9)]
for i in range(17): z=-.2850-i*.0098; R+=[(z,.0238,.0244,2.9),(z-.0009,.0233,.0239,2.85),(z-.0016,.0221,.0227,2.8),(z-.0030,.0221,.0227,2.8),(z-.0037,.0233,.0239,2.85),(z-.0046,.0238,.0244,2.9)]
R+=[(-.4560,.0236,.0242,2.9),(-.4660,.0228,.0234,2.8),(-.4715,.0212,.0216,2.6),(-.4735,.0180,.0182,2.4)]
mk('forend',loft([oval(z,TY+.0010,a,b,e,40) for z,a,b,e in R]),'walnut','pump',bev=0)
for q in(-1,1): mk('bar',box(q*.0163,TY+.0050,-.2080,.0026,.0098,.1260),'bright','pump',bev=.0006)
mk('nut',lathe([(.0140,0),(.0172,0),(.0172,.0040),(.0140,.0046)],36,axis((0,TY,-.4730),(0,0,-1))),'small','pump',bev=.0004)
# приклад: вертикальные срезы (z, верх, низ, полуширина, скруглённость)
K=catmull([(.0840,.0115,-.0310,.0178,3.2),(.0930,.0095,-.0370,.0180,2.9),(.1040,.0050,-.0480,.0172,2.5),(.1170,-.0010,-.0650,.0165,2.25),(.1290,-.0060,-.0830,.0163,2.15),(.1390,-.0080,-.0935,.0164,2.15),(.1490,-.0075,-.0965,.0167,2.2),(.1590,-.0030,-.0940,.0171,2.25),(.1690,.0025,-.0905,.0177,2.3),(.1800,.0045,-.0905,.0184,2.35),(.2050,.0040,-.0975,.0197,2.45),(.2500,.0010,-.1110,.0214,2.6),(.3000,-.0025,-.1255,.0224,2.75),(.3430,-.0055,-.1375,.0226,2.8)],4)
sec=lambda z,t,b,a,e,d=0,n=48: oval(z,(t+b)/2,a+d,(t-b)/2+d,e,n)
mk('stock',loft([sec(*k) for k in K]),'walnut',bev=.0010,smooth=60)
E=K[-1]; P=lambda z,d,sl=0: sec(z,E[1],E[2],E[3],E[4],d)
mk('spacer',loft([P(.3430,.0002),P(.3462,.0002)]),'spacer',bev=.0003)
pad=[P(.3462,-.0002),P(.3475,.0004)]
for i in range(3): z=.3500+i*.0048; pad+=[P(z,.0006),P(z+.0006,-.0014),P(z+.0020,-.0014),P(z+.0026,.0006)]
pad+=[P(.3660,.0006),P(.3695,-.0006),P(.3715,-.0040)]; mk('pad',loft(pad),'rubber',bev=0)
for y in(-.030,-.108): mk('padscrew',lathe([(0,-.002),(.0036,-.002),(.0036,.0003),(.0026,.0005),(0,.0005)],20,axis((0,y,.3716),(0,0,1))),'small',bev=0)
for y,z,q in((-.1220,.300,1),): mk('stud',lathe([(0,0),(.0045,0),(.0045,.0012),(.0026,.0024),(.0026,.0060),(.0036,.0072),(.0036,.0100),(.0022,.0112),(0,.0112)],20,axis((0,y-.0008,z),(0,-1,.27))),'small',bev=0)
# держатель и патроны слева
mk('saddle',prism([(-.1180,-.0290),(-.1180,.0230),(-.1140,.0265),(.0420,.0265),(.0460,.0230),(.0460,-.0290),(.0420,-.0325),(-.1140,-.0325)],-.0238,-.0204),'nylon',bev=.0010,smooth=30)
for i in range(6):
    z=-.1025+i*.0265; T=axis((-.0345,-.0385,z),(0,1,0)); mk('hull',lathe([(.0101,.0120),(.0101,.0640),(.0098,.0655),(.0088,.0660),(.0080,.0652),(.0046,.0632),(.0010,.0626),(0,.0626)],28,T),'hull',bev=0)
    for k in range(6): a=k*pi/3+.3; mk('crimp',box(-.0345+.0050*cos(a),.0252,z+.0050*sin(a),.0064,.0010,.0005,Matrix.Rotation(-a,4,'Y')),'hull',bev=0)
    mk('head',lathe([(0,.0012),(.0030,.0012),(.0030,.0004),(.0036,0),(.0106,0),(.0112,.0006),(.0112,.0016),(.0106,.0022),(.0102,.0030),(.0102,.0148),(.0104,.0152),(.0101,.0160)],28,T),'brass',bev=0); mk('primer',lathe([(0,.0006),(.0026,.0006),(.0029,.0014)],16,T),'bright',bev=0)
    mk('loop',lathe([(.0101,.0215),(.0113,.0212),(.0116,.0222),(.0116,.0440),(.0113,.0450),(.0101,.0447)],28,T),'nylon',bev=0); mk('stitch',box(-.0246,-.0054,z+.01325,.0030,.0235,.0052),'nylon',bev=.0008)
# ---------- собрать, развернуть, запечь ----------
dg=bpy.context.evaluated_depsgraph_get()
for o,p in PARTS:
    me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; a=me.attributes.new('pump','INT','FACE'); a.data.foreach_set('value',[p=='pump']*len(me.polygons))
for c in CUT: bpy.data.objects.remove(c)
for o,p in PARTS: o.select_set(True)
O=PARTS[0][0]; bpy.context.view_layer.objects.active=O; bpy.ops.object.join(); O.name='shotgun'
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=.0,area_weight=.3); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0012,rotate=True,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
print('треугольников',sum(len(p.vertices)-2 for p in O.data.polygons),flush=True)
SC.render.engine='CYCLES'; SC.cycles.device='CPU'; SC.cycles.use_denoising=False; SC.render.bake.margin=6; SC.render.bake.use_clear=True
def bake(name,kind,samples,color,k=1):
    im=bpy.data.images.new(name,SIZE//k,SIZE//k,alpha=False); im.colorspace_settings.name='sRGB' if color else 'Non-Color'; im.generated_color=(.5,.5,1,1) if kind=='NORMAL' else (0,0,0,1); SC.cycles.samples=samples
    for q in OUT.values():
        t=q['t']; k=t.nodes.new('ShaderNodeTexImage'); k.image=im; k.select=True; t.nodes.active=k
        if kind=='EMIT': t.links.new(q['e'].outputs[0],q['q'].inputs[0]); t.links.new(q['col' if color else 'orm'],q['e'].inputs[0])
        else: t.links.new(q['p'].outputs[0],q['q'].inputs[0])
    import time; t0=time.time(); bpy.ops.object.bake(type=kind); print(name,round(time.time()-t0),'с',flush=True); return im
C=bake('color','EMIT',6,True); MR=bake('orm','EMIT',4,False); NM=bake('normal','NORMAL',6,False); AO=bake('ao','AO',32,False,4); AO.scale(SIZE,SIZE)
import numpy as np
a=np.empty(SIZE*SIZE*4,'f4'); b=a.copy(); MR.pixels.foreach_get(a); AO.pixels.foreach_get(b); a[0::4]=b[0::4]; MR.pixels.foreach_set(a); MR.update()
m=bpy.data.materials.new('shotgun'); m.use_nodes=True; t=m.node_tree; p=[q for q in t.nodes if q.type=='BSDF_PRINCIPLED'][0]
def img(im): im.pack(); q=t.nodes.new('ShaderNodeTexImage'); q.image=im; return q.outputs[0]
t.links.new(img(C),p.inputs['Base Color']); q=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(img(MR),q.inputs[0]); t.links.new(q.outputs[1],p.inputs['Roughness']); t.links.new(q.outputs[2],p.inputs['Metallic']); n=t.nodes.new('ShaderNodeNormalMap'); t.links.new(img(NM),n.inputs['Color']); t.links.new(n.outputs[0],p.inputs['Normal'])
g=bpy.data.node_groups.new('glTF Material Output','ShaderNodeTree'); g.interface.new_socket('Occlusion',in_out='INPUT',socket_type='NodeSocketFloat'); k=t.nodes.new('ShaderNodeGroup'); k.node_tree=g; t.links.new(q.outputs[0],k.inputs[0])
pm=[d.value for d in O.data.attributes['pump'].data]; O.data.materials.clear(); O.data.materials.append(m); O.data.polygons.foreach_set('material_index',[0]*len(O.data.polygons))
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT'); O.data.polygons.foreach_set('select',pm); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
for o in bpy.context.selected_objects:
    if o is not O: o.name='pump'
for o in list(bpy.data.objects):
    for a in [x.name for x in o.data.attributes if x.name=='pump']: o.data.attributes.remove(o.data.attributes[a])
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE,'..','assets','shotgun_blender.glb'),export_format='GLB',export_image_format='WEBP',export_image_quality=88,export_tangents=False,export_animations=False)
print(os.path.getsize(os.path.join(HERE,'..','assets','shotgun_blender.glb'))//1024,'КБ')
bpy.ops.wm.save_as_mainfile(filepath=os.environ.get('SAVE','/tmp/w/shotgun.blend'),compress=True)
