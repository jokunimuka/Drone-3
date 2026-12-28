# Реалистичные лёгкий дрон, винт, дробовик, пулемёт, сеткомёт и гильзы. Запуск: python gear.py (нужны bpy, numpy, pillow) -> ../assets/gear.glb и gear.blend
# Координаты в коде как в игре: y вверх, -z вперёд, метры.
import bpy, bmesh, math, random, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__)); TMP=os.environ.get('GEAR_TMP','/tmp/gear_tex'); os.makedirs(TMP,exist_ok=True)
sin,cos,pi=math.sin,math.cos,math.pi; rs=np.random.RandomState(3); rnd=random.Random(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
# ---------- картинки ----------
def noise(n,oct=6,sx=1,sy=1,p=.55):
    o=np.zeros((n,n)); a=1; f=4
    for _ in range(oct):
        g=rs.rand(max(2,int(f*sy)),max(2,int(f*sx))); g=np.pad(g,2,mode='wrap'); im=Image.fromarray((g*255).astype('u1')); k0=n/(g.shape[1]-4); k1=n/(g.shape[0]-4)
        im=im.resize((int(g.shape[1]*k0),int(g.shape[0]*k1)),3).crop((int(2*k0),int(2*k1),int(2*k0)+n,int(2*k1)+n)); o+=np.asarray(im,float)/255*a; a*=p; f*=2
    return (o-o.min())/(o.max()-o.min())
def save(name,a): Image.fromarray(np.clip(a,0,255).astype('u1')).save(f'{TMP}/{name}.png'); return f'{TMP}/{name}.png'
n=256; y,x=np.mgrid[0:n,0:n]; c=32; tw=((x//c+y//c)%4<2); s=np.where(tw,np.abs((x%c)/c-.5),np.abs((y%c)/c-.5)); w=np.where(tw,24,52)*(1-1.0*s*s*2)+rs.rand(n,n)*7
save('carbon',np.dstack([w*.96,w,w*1.05])); save('carbon_r',np.dstack([np.zeros((n,n)),np.where(tw,78,120)+rs.rand(n,n)*18,np.zeros((n,n))]))
def scr(n,k,lo,hi,base):
    im=Image.new('L',(n,n),0); d=ImageDraw.Draw(im)
    for _ in range(k): a=rnd.gauss(0,.35); l=rnd.uniform(10,120); X,Y=rnd.uniform(0,n),rnd.uniform(0,n); d.line((X,Y,X+l*cos(a),Y+l*sin(a)),fill=rnd.randint(20,110))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(.5)),float)/255
N=noise(512); S=scr(512,170,0,0,0); save('metal_r',np.dstack([np.zeros((512,512)),105+N*70-S*70,np.full((512,512),235)])); m=40+N*14+S*60; save('metal_c',np.dstack([m,m*1.03,m*1.08]))
g=noise(512,6,.5,7,.7); h=noise(512,5,1,1); v=np.clip(g*.75+h*.25,0,1)[...,None]; save('wood',np.array([58,31,15])*(1-v)+np.array([146,88,47])*v)
N2=noise(256); p=30+N2*9+rs.rand(256,256)*5; save('poly',np.dstack([p,p*1.02,p*1.02])); save('poly_r',np.dstack([np.zeros((256,256)),165+N2*40+rs.rand(256,256)*20,np.zeros((256,256))]))
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
im=Image.new('RGB',(1024,448),(24,25,28)); d=ImageDraw.Draw(im); d.polygon([(0,300),(1024,190),(1024,448),(0,448)],fill=(196,142,22)); d.polygon([(0,285),(1024,175),(1024,186),(0,296)],fill=(225,225,220))
d.text((40,40),'1300',font=F(150),fill=(236,236,230)); d.text((455,110),'mAh',font=F(66),fill=(236,236,230)); d.text((660,34),'6S1P',font=F(76),fill=(236,190,60)); d.text((45,330),'22.2V  28.9Wh  LiPo',font=F(58),fill=(20,20,22)); d.text((770,325),'120C',font=F(70),fill=(20,20,22))
a=np.asarray(im,float); q=np.asarray(Image.fromarray((noise(512)*255).astype('u1')).resize((1024,448),3),float)[...,None]/255; save('label',a*(.72+.33*q))
# ---------- материалы ----------
MAT={}
def mat(name,col=(.5,.5,.5),rough=.5,metal=0,ctex=None,rtex=None,alpha=1,emit=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; b=[q for q in t.nodes if q.type=='BSDF_PRINCIPLED'][0]; I=b.inputs
    I['Base Color'].default_value=(*col,1); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal; I['Alpha'].default_value=alpha
    if ctex: q=t.nodes.new('ShaderNodeTexImage'); q.image=bpy.data.images.load(f'{TMP}/{ctex}.png'); t.links.new(q.outputs[0],I['Base Color'])
    if rtex:
        q=t.nodes.new('ShaderNodeTexImage'); q.image=bpy.data.images.load(f'{TMP}/{rtex}.png'); q.image.colorspace_settings.name='Non-Color'; s=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(q.outputs[0],s.inputs[0]); t.links.new(s.outputs[1],I['Roughness'])
        if metal: t.links.new(s.outputs[2],I['Metallic'])
    MAT[name]=m
def hx(h): return tuple(((c/255)/12.92 if c<11 else ((c/255+.055)/1.055)**2.4) for c in (h>>16&255,h>>8&255,h&255))
mat('carbon',rtex='carbon_r',ctex='carbon'); mat('gun',metal=1,ctex='metal_c',rtex='metal_r'); mat('steel',hx(0xb9bec4),.28,1); mat('dark',hx(0x24272b),.42,1); mat('copper',hx(0xc9803c),.35,1); mat('brass',hx(0xd9ac55),.3,1)
mat('poly',ctex='poly',rtex='poly_r'); mat('wood',rough=.48,ctex='wood'); mat('pcb',hx(0x14202b),.45); mat('chip',hx(0x101113),.4); mat('tpu',hx(0x2b2d30),.75); mat('bell',hx(0x8c1f1a),.3,.9); mat('red',hx(0xa3170f),.42); mat('wred',hx(0xa81c14),.5); mat('wblk',hx(0x131313),.55)
mat('yellow',hx(0xd39a12),.5); mat('label',rough=.32,ctex='label'); mat('strap',hx(0x17181a),.95); mat('glass',hx(0x05070c),.04,.3); mat('prop',hx(0x9a2c12),.18,0,alpha=.82); mat('white',hx(0xd8d6cc),.5); mat('olive',hx(0x40462f),.62); mat('rubber',hx(0x141312),.9)
# ---------- детали ----------
W=lambda p:Vector((p[0],-p[2],p[1]))                       # игра -> Blender
class Obj:
    def __init__(s,name): s.name=name; s.parts=[]
    def put(s,bm,m,smooth=40,uv=None,M=None):               # uv: во сколько метров укладывается картинка
        if M: bmesh.ops.transform(bm,matrix=M,verts=bm.verts)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); L=bm.loops.layers.uv.verify()
        if uv!='own':
            k=1/(uv or .02)
            for f in bm.faces:
                a=max(range(3),key=lambda i:abs(f.normal[i])); i,j=[(2,1),(2,0),(0,1)][a]
                for l in f.loops: q=l.vert.co; l[L].uv=(q[i]*k+.5,q[j]*k+.5)
        for f in bm.faces: f.smooth=True
        for e in bm.edges: e.smooth=len(e.link_faces)==2 and e.calc_face_angle(0)<math.radians(smooth)
        s.parts.append((bm,m)); return bm
    def box(s,x,y,z,w,h,l,m,bev=.0008,rot=None,seg=2,uv=None):
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(w,h,l),verts=bm.verts)
        if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,.45*min(w,h,l)),segments=seg,affect='EDGES',profile=.5)
        return s.put(bm,m,uv=uv,M=Matrix.Translation((x,y,z))@(rot or Matrix()))
    def lathe(s,prof,m,n=20,M=None,uv=None,smooth=40):       # prof: (радиус, вдоль y)
        bm=bmesh.new(); R=[[bm.verts.new((r*cos(i*2*pi/n),y,r*sin(i*2*pi/n))) for i in range(n)] if r>1e-6 else [bm.verts.new((0,y,0))] for r,y in prof]
        for a,b in zip(R,R[1:]):
            for i in range(n):
                q=[a[i%len(a)],a[(i+1)%len(a)],b[(i+1)%len(b)],b[i%len(b)]]; u=[]
                for v in q:
                    if v not in u: u.append(v)
                if len(u)>2: bm.faces.new(u)
        return s.put(bm,m,smooth,uv,M)
    def cyl(s,a,b,r,m,n=12,r2=None,bev=0,uv=None):
        a,b=Vector(a),Vector(b); d=b-a; L=d.length; r2=r if r2 is None else r2; e=bev; P=[(0,0),(r-e,0),(r,e),(r2,L-e),(r2-e,L),(0,L)] if e else [(0,0),(r,0),(r2,L),(0,L)]
        return s.lathe(P,m,n,Matrix.Translation(a)@d.to_track_quat('Y','X').to_matrix().to_4x4(),uv)
    def tube(s,pts,r,m,n=7,k=5):                            # провод по точкам
        P=[Vector(p) for p in pts]; C=[]
        for i in range(len(P)-1):
            a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
            for j in range(k): t=j/k; C.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
        C.append(P[-1]); bm=bmesh.new(); R=[]; up=None
        for i,c in enumerate(C):
            t=(C[min(i+1,len(C)-1)]-C[max(i-1,0)]).normalized(); up=(up-t*up.dot(t)).normalized() if up else t.orthogonal().normalized(); w=t.cross(up); R.append([bm.verts.new(c+(up*cos(q*2*pi/n)+w*sin(q*2*pi/n))*r) for q in range(n)])
        for a,b in zip(R,R[1:]):
            for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
        bm.faces.new(R[0]); bm.faces.new(R[-1]); return s.put(bm,m,60)
    def plate(s,pts,y,h,m,bev=.0003,uv=.017):       # пластина в плоскости xz
        bm=bmesh.new(); f=bm.faces.new([bm.verts.new((a,y,b)) for a,b in pts]); r=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,h,0),verts=[q for q in r['geom'] if isinstance(q,bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); ed=[e for e in bm.edges if abs(e.verts[0].co.y-e.verts[1].co.y)<1e-7]
        if bev: bmesh.ops.bevel(bm,geom=ed,offset=bev,segments=1,affect='EDGES')
        return s.put(bm,m,25,uv)
    def rings(s,R,m,smooth=50,uv=None,cap=True):            # тело по сечениям
        bm=bmesh.new(); V=[[bm.verts.new(p) for p in r] for r in R]; n=len(V[0])
        for a,b in zip(V,V[1:]):
            for i in range(n): bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i]))
        if cap: bm.faces.new(V[0]); bm.faces.new(V[-1])
        return s.put(bm,m,smooth,uv)
    def done(s,reach,loc=(0,0,0)):
        T=[];V=[];F=[]
        for bm,_ in s.parts:
            k=len(V); bm.verts.index_update(); V+=[v.co.copy() for v in bm.verts]; F+=[[k+v.index for v in f.verts] for f in bm.faces]
        T=BVHTree.FromPolygons(V,F); D=[Vector((cos(i*2.39996)*math.sqrt(1-((i+.5)/40)**2),(i+.5)/40,sin(i*2.39996)*math.sqrt(1-((i+.5)/40)**2))) for i in range(40)]
        names=[]; allb=bmesh.new(); U=allb.loops.layers.uv.new('UVMap'); C=allb.loops.layers.color.new('Col'); tri=0
        for bm,m in s.parts:
            if m not in names: names.append(m)
            mi=names.index(m); L=bm.loops.layers.uv.verify(); vm={v:allb.verts.new(W(v.co)) for v in bm.verts}; ao={}
            for f in bm.faces:
                q=allb.faces.new([vm[v] for v in f.verts]); q.material_index=mi; q.smooth=True; tri+=len(f.verts)-2
                for a,b in zip(f.loops,q.loops):
                    b[U].uv=a[L].uv; k=(a.vert,tuple(round(c) for c in f.normal*2))
                    if k not in ao:
                        nn=(f.normal+a.vert.normal*.3).normalized(); Q=nn.to_track_quat('Y','X').to_matrix(); o=a.vert.co.lerp(f.calc_center_median(),.03)+nn*reach*.008; e=0
                        for d in D: h=T.ray_cast(o,Q@d,reach); e+=1 if h[0] is None else h[3]/reach*.6
                        ao[k]=.3+.7*e/len(D)
                    x=ao[k]; b[C]=(x,x,x,1)
            for e in bm.edges:
                if not e.smooth:
                    g=allb.edges.get([vm[v] for v in e.verts]); 
                    if g: g.smooth=False
        me=bpy.data.meshes.new(s.name); allb.to_mesh(me); [me.materials.append(MAT[m]) for m in names]; ob=bpy.data.objects.new(s.name,me); ob.location=W(loc); bpy.context.scene.collection.objects.link(ob); print(s.name,tri,'треугольников,',len(names),'материалов'); return ob
RX=lambda a:Matrix.Rotation(a,4,'X'); RY=lambda a:Matrix.Rotation(a,4,'Y'); RZ=lambda a:Matrix.Rotation(a,4,'Z'); TR=lambda *p:Matrix.Translation(p)
# ---------- дрон 5 дюймов: моторы в (±.08, ±.08) ----------
d=Obj('racer')
def screw(x,y,z,r=.0026,up=1): M=TR(x,y,z)@(Matrix() if up>0 else RX(pi)); d.lathe([(r,0),(r,.0009),(r*.8,.0015),(r*.45,.0016),(r*.45,.0007),(0,.0007)],'dark',12,M)
B=[(-.015,-.060),(.015,-.060),(.0175,-.054),(.0175,-.040),(.0225,-.030),(.0225,.038),(.0185,.050),(.0185,.062),(.0145,.068),(-.0145,.068),(-.0185,.062),(-.0185,.050),(-.0225,.038),(-.0225,-.030),(-.0175,-.040),(-.0175,-.054)]
d.plate(B,-.0095,.0025,'carbon'); d.plate(B,-.002,.0022,'carbon'); d.plate([(x*.86,z*1.02) for x,z in B],.0230,.0022,'carbon')
for sx in(-1,1):
    for z in(-.052,-.026,.030,.058): d.cyl((sx*.0145,.0002,z),(sx*.0145,.0230,z),.0026,'bell' if z in(-.052,.058) else 'dark',10); screw(sx*.0145,.0252,z); screw(sx*.0145,-.0095,z,up=-1)
for sx in(-1,1):
    for sz in(-1,1):
        u=Vector((sx,0,sz)).normalized(); w=Vector((-u.z,0,u.x)); P=lambda a,b,y=0:u*a+w*b+Vector((0,y,0)); x,z=sx*.08,sz*.08
        A=[(.010,-.0095),(.034,-.0080),(.060,-.0068),(.094,-.0068),(.101,-.0095),(.107,-.0135),(.114,-.0148),(.1215,-.0120),(.1262,-.0065),(.128,0)]; A+=[(a,-b) for a,b in A[-2::-1]]
        d.plate([tuple(P(a,b).xz) for a,b in A],-.0070,.0050,'carbon',.0006)
        for a in(45,135,225,315): q=math.radians(a); screw(x+.0085*cos(q),-.0070,z+.0085*sin(q),.0022,-1)
        M=TR(x,-.0020,z); d.lathe([(0,0),(.0135,0),(.0138,.0006),(.0138,.0020),(.0105,.0026),(.006,.003),(.006,.0045)],'dark',28,M)   # статор
        for i in range(12): a=i*pi/6; d.box(x+.0088*cos(a),.0050,z+.0088*sin(a),.0068,.0056,.0032,'copper',.0011,RY(-a),1)
        Y=.0022                                                                                                          # колокол
        d.lathe([(.0128,Y-.0016),(.0141,Y-.0016),(.0141,Y+.0066),(.0138,Y+.0074),(.0112,Y+.0088),(.0108,Y+.0082),(.0128,Y+.0062),(.0128,Y-.0016)],'dark',36,TR(x,0,z)); d.lathe([(.01415,Y+.0050),(.01425,Y+.0052),(.01425,Y+.0064),(.01385,Y+.0074),(.0138,Y+.0074)],'bell',36,TR(x,0,z))
        for i in range(8): a=i*pi/4+.2; d.box(x+.0080*cos(a),Y+.0083,z+.0080*sin(a),.0072,.0014,.0021,'bell',.0004,RY(-a)@RZ(-.12),1)
        d.lathe([(.0056,Y+.0070),(.0060,Y+.0092),(.0054,Y+.0102),(.0026,Y+.0104),(.0025,Y+.0225),(0,Y+.0225)],'bell',20,TR(x,0,z)); 
        T=.0218; d.lathe([(.0054,T),(.0054,T+.0008)]+[(.0040,T+.0010),(.0040,T+.0044),(.0032,T+.0052),(0,T+.0052)],'dark',6 if 0 else 12,TR(x,0,z),smooth=30)
        for k,c in((-.0024,'wred'),(0,'wblk'),(.0024,'wblk')): d.tube([P(.100,k,-.0008),P(.085,k,-.0010),P(.06,k*.95,-.0009),P(.038,k*.8,.0002),(sx*.0165,.0052,sz*.012+.004+k*.8),(sx*.0125,.0056,sz*.010+.004+k*.8)],.00095,c,6,4)
        for a in(.058,.084): d.box(*P(a,0,-.0045),.0150,.0062,.0030,'wblk',.0006,RY(math.atan2(u.x,u.z)),1)                 # стяжки
        d.box(*P(.072,0,-.0013),.0090,.0012,.0110,'pcb',.0002,RY(math.atan2(u.x,u.z)),1); [d.box(*P(.068+i*.0026,-.0022+j*.0044,-.0002),.0017,.0011,.0017,'white',.0003,RY(math.atan2(u.x,u.z)),1) for i in range(4) for j in(0,1)]
def board(y,s,z0=.004):
    d.box(0,y,z0,s,.0014,s,'pcb',.0002)
    for a in(-1,1):
        for b in(-1,1): d.lathe([(.0026,0),(.0030,.0006),(.0030,.0016),(.0014,.0022)],'copper',10,TR(a*(s/2-.0033),y-.0004,z0+b*(s/2-.0033)))
    r=random.Random(int(y*1e4))
    for i in range(26): d.box(r.uniform(-.4,.4)*s*.8,y+.0011,z0+r.uniform(-.4,.4)*s*.8,r.uniform(.0008,.0026),r.uniform(.0007,.0014),r.uniform(.0008,.0026),r.choice(['chip','chip','white','steel']),.0001,None,1)
board(.0052,.036); board(.0125,.032); d.box(0,.0143,.004,.0072,.0012,.0072,'chip',.0002); d.box(.009,.0143,.009,.0035,.0012,.0035,'steel',.0002)
for i in range(8):
    a=-1 if i<4 else 1; d.box(a*.0132,.0068,.004+(i%4-1.5)*.0062,.0052,.0014,.0048,'chip',.0002)
d.cyl((.006,.0080,.031),(.006,.0080,.048),.0042,'dark',16,bev=.0006); d.box(-.004,.0060,.040,.0170,.0075,.0180,'dark',.0008)       # конденсатор и передатчик видео
for i in range(6): d.box(-.004,.0102,.033+i*.0028,.0160,.0016,.0008,'dark',.0001,None,1)
for s in(-1,1): d.box(s*.0125,.0085,-.052,.0030,.0200,.0200,'tpu',.0010)                                                      # крепление камеры
C=TR(0,.0100,-.0560)@RX(math.radians(25)); d.box(0,0,0,.0195,.0195,.0140,'chip',.0014,None,3); bm,_=d.parts[-1]; bmesh.ops.transform(bm,matrix=C,verts=bm.verts)
F=C@TR(0,0,-.006)@RX(-pi/2); d.lathe([(.0088,0),(.0088,.0030),(.0080,.0036),(.0074,.0036),(.0074,.0085),(.0080,.0088),(.0080,.0120),(.0074,.0126),(.0062,.0126),(.0056,.0112)],'chip',28,F); d.lathe([(.0060,.0108),(.0045,.0120),(.0022,.0127),(0,.0129)],'glass',24,F)
Y=.0252+.0165; bz=.010                                                                                                         # батарея сверху
bm=d.box(0,Y,bz,.0360,.0320,.0740,'chip',.0040,None,3)
for s in(-1,1): 
    q=bmesh.new(); L=q.loops.layers.uv.verify(); f=q.faces.new([q.verts.new((s*.01815,Y+a*.0125,bz-s*b*.0330)) for a,b in((-1,1),(-1,-1),(1,-1),(1,1))]); [setattr(l[L],'uv',t) for l,t in zip(f.loops,((1,0),(0,0),(0,1),(1,1)))]; d.put(q,'label',uv='own')
q=bmesh.new(); L=q.loops.layers.uv.verify(); f=q.faces.new([q.verts.new((a*.0142,Y+.01612,bz+b*.0330)) for a,b in((-1,-1),(-1,1),(1,1),(1,-1))]); [setattr(l[L],'uv',t) for l,t in zip(f.loops,((0,1),(0,0),(1,0),(1,1)))]; [setattr(l[L],'uv',(l[L].uv.y,l[L].uv.x)) for l in f.loops]; d.put(q,'label',uv='own')
for z in(bz-.017,bz+.019):
    o=lambda e:[(-.0180-e,Y+.0125),(-.0150,Y+.0160+e),(.0150,Y+.0160+e),(.0180+e,Y+.0125),(.0180+e,.0225),(-.0180-e,.0225)]
    d.rings([[(a,b,z-.0075) for a,b in o(.0002)],[(a,b,z-.0075) for a,b in o(.0016)],[(a,b,z+.0075) for a,b in o(.0016)],[(a,b,z+.0075) for a,b in o(.0002)]],'strap',30,cap=False)
d.box(.004,Y+.0184,bz-.017,.0170,.0022,.0148,'strap',.0008); d.box(-.0100,Y+.0186,bz+.019,.0030,.0030,.0180,'dark',.0010)
for s,c in((1,'wred'),(-1,'wblk')): d.tube([(s*.004,Y+.004,bz+.0365),(s*.0055,Y+.002,bz+.050),(s*.0062,Y-.012,bz+.058),(s*.0042,Y-.020,bz+.063)],.0021,c,9,7); d.tube([(s*.0042,Y-.027,bz+.067),(s*.0048,.0080,bz+.060),(s*.0050,.0055,.052),(s*.006,.0050,.022)],.0019,c,8,6)
d.box(0,Y-.0235,bz+.0650,.0165,.0085,.0185,'yellow',.0014,RX(.35)); 
d.tube([(-.010,Y+.006,bz+.036),(-.0125,Y+.003,bz+.046),(-.012,Y-.006,bz+.049),(-.011,Y-.013,bz+.042)],.0022,'white',8,6); d.box(-.011,Y-.0135,bz+.040,.0180,.0050,.0070,'white',.0006)
d.box(0,.0125,.0700,.0230,.0150,.0060,'tpu',.0016); d.cyl((0,.013,.071),(0,.046,.086),.0016,'wblk',9); K=TR(0,.046,.086)@RX(math.radians(24)); d.lathe([(.0018,0),(.0030,.0010),(.0072,.0022),(.0080,.0040),(.0080,.0120),(.0070,.0140),(0,.0146)],'chip',24,K); d.lathe([(.00806,.0052),(.00812,.0054),(.00812,.0066),(.00806,.0068)],'red',24,K)
for s in(-1,1): d.tube([(s*.008,.012,.070),(s*.020,.016,.078),(s*.034,.022,.086),(s*.052,.030,.096)],.0008,'wblk',6,4); d.tube([(s*.050,.029,.095),(s*.066,.0365,.1035)],.0015,'white',6,2)
d.box(0,-.0105,.004,.030,.0020,.052,'tpu',.0008)
d.done(.035)
p=Obj('prop'); R0=.0648; p.lathe([(.0026,-.0032),(.0060,-.0032),(.0066,-.0026),(.0066,.0026),(.0058,.0034),(.0026,.0034),(.0026,-.0032)],'prop',24)      # винт: профиль с толщиной и закруткой
for k in range(3):
    T=RY(k*2*pi/3); R=[]
    for i in range(17):
        r=i/16; x=.0045+r*(R0-.0045); ch=np.interp(r,[0,.12,.3,.5,.7,.88,.96,1],[.0060,.0090,.0142,.0152,.0140,.0110,.0078,.0030]); an=math.radians(36-25*r**.8); th=.0011*(1-.6*r); sw=.0026*sin(pi*r)-.0042*r**3; q=[]
        for c,t in((-.5,0),(-.32,.8),(0,1),(.3,.6),(.5,0),(.3,-.25),(0,-.35),(-.32,-.3)): a=c*ch; h=t*th*.5+.0010*(1-4*c*c); q.append(T@Vector((x,-sin(an)*a+cos(an)*h,cos(an)*a+sin(an)*h+sw)))
        R.append(q)
    p.rings(R,'prop',60)
p.done(.02,(.25,0,0))
# ---------- помповый дробовик: начало у задней части коробки, ствол в -z ----------
g=Obj('shotgun'); SW=TR(0,0,0)
def prof(P,m,seg=20,uv=.12,smooth=60,to=None):                       # сечения (z, центр y, полуширина, полувысота, степень скругления)
    R=[]
    for z,y,a,b,e in P: R.append([Vector((a*math.copysign(abs(cos(t))**(2/e),cos(t)),y+b*math.copysign(abs(sin(t))**(2/e),sin(t)),z)) for t in [(i+.5)*2*pi/seg for i in range(seg)]])
    (to or g).rings(R,m,smooth,uv)
pump=Obj('pump'); prof([(.086,-.006,.0150,.0250,5),(.084,-.005,.0172,.0275,6),(.060,-.002,.0205,.0310,7),(-.120,-.001,.0205,.0310,7),(-.140,-.001,.0200,.0300,6),(-.146,-.001,.0185,.0280,5)],'gun',32,.16)
g.box(.0203,.010,-.045,.0016,.0170,.0720,'dark',.0005); g.box(.0207,.010,-.050,.0014,.0130,.0580,'steel',.0004); g.box(0,-.0325,-.055,.0240,.0030,.0800,'dark',.0010)
g.cyl((0,.0140,-.140),(0,.0140,-.690),.0122,'gun',28,.0112,.0006,.16); g.lathe([(.0088,0),(.0088,-.05),(0,-.05)],'chip',20,TR(0,.0140,-.6905)@RX(-pi/2)@TR(0,0,0)); g.lathe([(.0150,0),(.0154,.003),(.0154,.012),(.0135,.016)],'gun',28,TR(0,.0140,-.142)@RX(-pi/2),.16)
g.cyl((0,-.0150,-.140),(0,-.0150,-.600),.0128,'gun',24,.0128,.0005,.16); g.lathe([(.0128,0),(.0148,.0010)]+[(.0148+.0005*(i%2),.002+i*.0020) for i in range(9)]+[(.0135,.0215),(.0060,.0240),(0,.0240)],'gun',28,TR(0,-.0150,-.598)@RX(-pi/2),.16,30)
g.box(0,0,-.575,.0060,.0200,.0160,'gun',.0010,None,2,.16); g.lathe([(.0132,0),(.0146,.001),(.0146,.013),(.0132,.014)],'gun',24,TR(0,.0140,-.568)@RX(-pi/2),.16); g.lathe([(.0138,0),(.0152,.001),(.0152,.013),(.0138,.014)],'gun',24,TR(0,-.0150,-.568)@RX(-pi/2),.16)
for i in range(44): g.box(0,.0268,-.170-i*.0116,.0064,.0022,.0070,'gun',.0003,None,1,.16)
g.box(0,.0290,-.427,.0068,.0020,.5160,'gun',.0004,None,1,.16); g.cyl((0,.0325,-.676),(0,.0325,-.683),.0016,'brass',10); g.cyl((0,.0290,-.6795),(0,.0325,-.6795),.0010,'steel',8); g.box(0,.0330,.030,.0110,.0050,.0120,'dark',.0012)
R=[(-.262,-.0150,.0205,.0200,3.0)]; 
for i in range(15): z=-.268-i*.0118; R+=[(z,-.0155,.0236,.0238,3.2),(z-.0040,-.0155,.0236,.0238,3.2),(z-.0055,-.0155,.0218,.0220,3.2),(z-.0103,-.0155,.0218,.0220,3.2)]
R+=[(-.447,-.0155,.0230,.0230,3),(-.455,-.0150,.0195,.0190,2.6)]; prof(R,'wood',24,.13,35,pump); [pump.box(s*.0165,-.012,-.205,.0024,.0100,.1250,'steel',.0005) for s in(-1,1)]
prof([(.078,-.0060,.0165,.0260,3.4),(.090,-.0080,.0172,.0262,2.8),(.110,-.0150,.0165,.0245,2.3),(.130,-.0240,.0160,.0225,2.1),(.148,-.0330,.0160,.0220,2.1),(.165,-.0375,.0165,.0240,2.2),(.185,-.0390,.0172,.0290,2.4),(.215,-.0410,.0185,.0370,2.7),(.260,-.0450,.0200,.0470,2.9),(.310,-.0500,.0210,.0560,3.0),(.342,-.0535,.0212,.0600,3.0)],'wood',28,.13,70)
prof([(.342,-.0535,.0214,.0605,3),(.346,-.0538,.0218,.0615,3),(.360,-.0545,.0214,.0610,3),(.364,-.0545,.0190,.0585,3)],'rubber',28)
g.tube([(0,-.030,.034),(0,-.052,.030),(0,-.0600,.012),(0,-.0600,-.010),(0,-.0520,-.028),(0,-.030,-.034)],.0032,'gun',9,7); g.tube([(0,-.028,.004),(0,-.040,.0045),(0,-.050,-.001),(0,-.0535,-.006)],.0024,'steel',8,5); g.cyl((-.0225,-.026,.022),(.0225,-.026,.022),.0035,'dark',12,bev=.0006)
for x in(-1,1): [g.cyl((x*.0200,-.020,z),(x*.0212,-.020,z),.0024,'dark',10) for z in(.040,-.012)]
g.box(-.0232,-.002,-.040,.0040,.0340,.1560,'poly',.0012,None,2,.05)                                                           # патроны сбоку
for i in range(6): z=-.105+i*.0262; g.cyl((-.0350,-.0230,z),(-.0350,.0330,z),.0099,'red',18,bev=.0010); g.lathe([(.0088,-.0010),(.0109,-.0010),(.0111,0),(.0109,.0012),(.0102,.0016),(.0102,.0150),(.0099,.0152)],'brass',18,TR(-.0350,-.0300,z)); g.box(-.0350,.002,z,.0218,.0120,.0218,'poly',.0040,None,2,.05)
g.tube([(0,-.0310,-.572),(-.006,-.0380,-.570),(-.012,-.060,-.52),(-.018,-.105,-.36),(-.020,-.140,-.10),(-.018,-.140,.13),(-.008,-.122,.28),(0,-.108,.31)],.0024,'strap',7,8)
g.done(.06,(.25,.3,0)); pump.done(.06,(.25,.3,0))
q=Obj('shell12'); q.cyl((0,-.024,0),(0,.034,0),.0099,'red',16,bev=.0012); q.lathe([(0,-.0325),(.0040,-.0325),(.0045,-.0318),(.0109,-.0318),(.0112,-.0310),(.0109,-.0298),(.0102,-.0294),(.0102,-.0140),(.0099,-.0138)],'brass',16); q.done(.02,(.5,.3,0))
q=Obj('case762'); q.lathe([(0,-.0265),(.0060,-.0265),(.0062,-.0258),(.0052,-.0250),(.0061,-.0240),(.0058,.0120),(.0042,.0180),(.0042,.0265),(.0036,.0265),(.0036,.0180)],'brass',12); q.done(.02,(.55,.3,0))
# ---------- единый пулемёт с коробом: начало у задней части коробки, ствол в -z ----------
g=Obj('mg'); g.box(0,.002,-.080,.0520,.0620,.3600,'gun',.0040,None,3,.16); g.box(0,.0390,-.075,.0480,.0180,.2500,'gun',.0060,None,3,.16); g.box(0,.0500,-.175,.0300,.0070,.0360,'gun',.0015,None,2,.16); g.box(0,.0560,-.170,.0100,.0110,.0080,'dark',.0010)
for z in(-.19,-.04,.05): g.cyl((-.0270,.012,z),(.0270,.012,z),.0042,'dark',10)
g.box(.0290,.0230,-.105,.0120,.0260,.0700,'gun',.0020,None,2,.16); g.box(-.0275,.0060,-.080,.0030,.0220,.1000,'dark',.0008); g.box(.0290,-.0060,-.010,.0060,.0080,.1300,'dark',.0010); g.cyl((.030,-.006,.040),(.052,-.006,.040),.0060,'dark',12,bev=.0010)
g.cyl((0,.0120,-.255),(0,.0120,-.830),.0125,'gun',24,.0105,.0008,.16); [g.lathe([(.0122,0),(.0165,.0010),(.0165,.0040),(.0122,.0050)],'gun',20,TR(0,.0120,-.275-i*.0135)@RX(-pi/2),.16) for i in range(9)]
g.lathe([(.0105,0),(.0135,.002),(.0135,.012),(.0175,.050),(.0175,.056),(.0110,.056),(.0085,.010)],'gun',20,TR(0,.0120,-.828)@RX(-pi/2),.16); g.cyl((0,-.0170,-.255),(0,-.0170,-.620),.0100,'gun',18,.0100,.0008,.16); g.box(0,-.002,-.610,.0200,.0480,.0260,'gun',.0030,None,2,.16)
g.box(0,.0400,-.780,.0040,.0440,.0060,'gun',.0008,None,1,.16); [g.box(x,.0560,-.780,.0025,.0200,.0100,'gun',.0006,None,1,.16) for x in(-.0085,.0085)]; g.cyl((0,.0120,-.772),(0,.0120,-.788),.0150,'gun',18,bev=.0010)
prof([(-.262,-.017,.0200,.0170,3),(-.270,-.018,.0265,.0225,3),(-.300,-.018,.0270,.0235,3),(-.400,-.018,.0265,.0225,3),(-.425,-.017,.0210,.0170,3)],'poly',24,.05)
g.tube([(-.004,.0200,-.300),(-.026,.026,-.296),(-.040,.024,-.280),(-.044,.020,-.240),(-.044,.020,-.215)],.0048,'dark',9,7); g.cyl((-.044,.020,-.262),(-.044,.020,-.190),.0095,'poly',14,bev=.0020)
bm=g.box(0,-.075,.062,.0300,.0950,.0400,'poly',.0100,RX(-.30),4,.05); g.tube([(0,-.028,.032),(0,-.055,.026),(0,-.062,.002),(0,-.050,-.018),(0,-.028,-.022)],.0030,'gun',8,6); g.tube([(0,-.026,.004),(0,-.040,.004),(0,-.048,-.003)],.0024,'steel',8,5)
prof([(.100,.000,.0170,.0260,4),(.125,-.004,.0165,.0240,4),(.160,-.010,.0165,.0235,3.5),(.225,-.010,.0170,.0260,3.5),(.300,-.018,.0180,.0400,3.5),(.375,-.030,.0190,.0600,3.8),(.388,-.032,.0180,.0590,3.6)],'poly',26,.05); prof([(.388,-.032,.0185,.0600,3.6),(.400,-.032,.0175,.0590,3.5)],'rubber',26)
g.done(.07,(.25,.6,0))
bx=Obj('mg_box'); bx.box(0,-.100,-.095,.0760,.1180,.1500,'olive',.0060,None,3); [bx.box(x,-.100,-.095,.0020,.0860,.0160,'olive',.0008,None,1) for x in(-.0385,.0385) for _ in(0,)]; [bx.box(x,-.100,z,.0030,.0900,.0060,'olive',.0012,None,1) for x in(-.0385,.0385) for z in(-.140,-.050)]; bx.box(0,-.0400,-.095,.0800,.0090,.1540,'olive',.0025); bx.box(0,-.105,-.018,.0200,.0300,.0040,'dark',.0010); bx.done(.07,(.25,.6,0))
bl=Obj('mg_belt')
for i in range(7):
    a=i/6; c=Vector((.036+.020*sin(a*pi*.62),.0260-.066*a,-.100)); an=-a*1.1; bl.cyl(c+Vector((0,0,.030)),c+Vector((0,0,-.012)),.0058,'brass',10); bl.cyl(c+Vector((0,0,-.012)),c+Vector((0,0,-.024)),.0056,'brass',10,.0040); bl.cyl(c+Vector((0,0,-.024)),c+Vector((0,0,-.046)),.0039,'copper',9,.0008); bl.box(c.x,c.y,c.z+.004,.0140,.0140,.0140,'dark',.0040,RZ(an),1)
bl.done(.03,(.25,.6,0))
bp=Obj('mg_leg'); bp.cyl((0,0,0),(0,-.300,0),.0065,'gun',12,.0050,.0005,.16); bp.cyl((0,-.120,0),(0,-.190,0),.0085,'gun',12,bev=.0008); bp.box(0,-.302,.006,.0260,.0050,.0340,'gun',.0015); bp.done(.05,(.1,.6,0))
# ---------- сеткомёт: труба, сменная кассета с четырьмя грузами, две рукоятки ----------
g=Obj('net'); g.lathe([(.0300,0),(.0420,.0030),(.0450,.0080),(.0450,.0300),(.0410,.0340),(.0410,.2300),(.0450,.2340),(.0450,.2520),(.0400,.2560)],'olive',32,TR(0,0,.075)@RX(-pi/2)); g.lathe([(0,0),(.0300,0),(.0300,.004)],'dark',24,TR(0,0,.076)@RX(-pi/2)); [g.lathe([(.0412,0),(.0424,.001),(.0424,.004),(.0412,.005)],'dark',32,TR(0,0,.020-i*.030)@RX(-pi/2)) for i in range(6)]
g.box(0,.0480,-.050,.0180,.0100,.1900,'gun',.0020,None,2,.16); [g.box(0,.0550,.035-i*.0130,.0200,.0050,.0070,'gun',.0006,None,1,.16) for i in range(14)]; g.box(0,.0660,.010,.0030,.0180,.0040,'dark',.0008); g.box(0,.0660,-.120,.0030,.0180,.0040,'dark',.0008); g.cyl((0,.0790,.014),(0,.0790,.004),.0060,'dark',14)
g.box(0,-.0480,-.010,.0300,.0160,.1300,'poly',.0040,None,2,.05); g.box(0,-.108,.040,.0320,.1050,.0420,'poly',.0110,RX(-.28),4,.05); g.tube([(0,-.054,.008),(0,-.084,.002),(0,-.090,-.022),(0,-.078,-.044),(0,-.054,-.048)],.0032,'dark',8,6); g.tube([(0,-.054,-.018),(0,-.066,-.018),(0,-.076,-.026)],.0026,'steel',8,5)
g.box(0,-.0500,-.145,.0260,.0120,.0600,'poly',.0030); g.lathe([(.0120,0),(.0170,-.004),(.0165,-.030),(.0185,-.060),(.0175,-.095),(.0120,-.105),(0,-.105)],'poly',20,TR(0,-.054,-.145),.05)
g.box(-.0425,.0100,-.030,.0030,.0220,.0700,'yellow',.0008); g.done(.07,(.25,.9,0))
h=Obj('net_head'); h.lathe([(.0385,0),(.0400,.004),(.0400,.030),(.0620,.0520),(.0660,.0580),(.0660,.1500),(.0640,.1540),(.0600,.1540),(.0590,.1200),(0,.1200)],'poly',32,TR(0,0,-.178)@RX(-pi/2),.05); h.lathe([(.0664,.090),(.0672,.091),(.0672,.108),(.0664,.109)],'yellow',32,TR(0,0,-.178)@RX(-pi/2))
for i in range(4): a=pi/4+i*pi/2; h.cyl((.046*cos(a),.046*sin(a),-.215),(.060*cos(a),.060*sin(a),-.340),.0115,'gun',16,bev=.0010,uv=.16); h.cyl((.0601*cos(a),.0601*sin(a),-.336),(.0607*cos(a),.0607*sin(a),-.3425),.0082,'brass',12)
r=random.Random(3)
for i in range(16): a,b=r.uniform(0,6.28),r.uniform(0,6.28); h.tube([(.050*cos(a),.050*sin(a),-.300),(.02*cos(a+b),.02*sin(a+b),-.309),(.050*cos(b),.050*sin(b),-.300)],.0014,'white',5,5)
h.done(.07,(.25,.9,0))

bpy.ops.export_scene.gltf(filepath=HERE+'/../assets/gear.glb',export_format='GLB',export_yup=True,export_apply=True,export_image_format='WEBP',export_image_quality=85,export_vertex_color='ACTIVE',export_all_vertex_colors=True,export_normals=True,export_tangents=False)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=HERE+'/gear.blend',compress=True); print('gear.glb',os.path.getsize(HERE+'/../assets/gear.glb')//1024,'КБ')
