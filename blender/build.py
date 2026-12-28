# Модели игры. Запуск: python build.py (нужен пакет bpy, то есть Blender 5) -> models.blend и ../models.js
# Координаты в коде как в игре: y вверх, -z вперёд, метры. В .blend всё повёрнуто под Blender (z вверх).
import bpy, bmesh, math, random, base64, json, os, sys
import numpy as np
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__)); rnd=random.Random(5)
sin,cos,pi=math.sin,math.cos,math.pi
def rgb(h): return ((h>>16&255)/255,(h>>8&255)/255,(h&255)/255)
class M:
    def __init__(s): s.v=[]; s.f=[]; s.c=[]
    def add(s,v,f,c):
        k=len(s.v); s.v+=[Vector(p) for p in v]
        for i,q in enumerate(f): s.f.append([k+j for j in q]); x=c(i) if callable(c) else c; s.c.append(rgb(x) if isinstance(x,int) else x)
        return s
    def join(s,o,m=None): return s.add([(m@p if m else p) for p in o.v],o.f,lambda i:o.c[i])
def camo(*t): return lambda i:rnd.choice(t)
def loft(m,R,n,col,p=2,cap=(1,1),axis='y',turn=0):
    v=[];f=[]
    for (cx,cy,cz,a,b) in R:
        for i in range(n):
            t=turn+2*pi*i/n; c,s=cos(t),sin(t); x=math.copysign(abs(c)**(2/p),c)*a; y=math.copysign(abs(s)**(2/p),s)*b
            v.append((cx+x,cy,cz+y) if axis=='y' else (cx+x,cy+y,cz))
    for r in range(len(R)-1):
        for i in range(n):
            j=(i+1)%n; q=[r*n+i,(r+1)*n+i,(r+1)*n+j,r*n+j]; f.append(q if axis=='y' else q[::-1])
    top=list(range((len(R)-1)*n,len(R)*n)); bot=list(range(n))
    if R[0][1 if axis=='y' else 2]>R[-1][1 if axis=='y' else 2]: f=[q[::-1] for q in f]; top,bot=top[::-1],bot[::-1]
    if axis=='z': top,bot=top[::-1],bot[::-1]
    if cap[0]: f.append(bot)
    if cap[1]: f.append(top[::-1])
    return m.add(v,f,col)
def bb(m,x,y,z,w,h,l,col,bev=.12,rot=(0,0,0),seg=1,taper=1):
    b=bmesh.new(); bmesh.ops.create_cube(b,size=1)
    for q in b.verts: q.co=Vector((q.co.x*w,q.co.y*h,q.co.z*l)); q.co.xz=(q.co.x*(taper if q.co.y>0 else 1),q.co.z*(taper if q.co.y>0 else 1))
    if bev: bmesh.ops.bevel(b,geom=b.edges[:],offset=bev*min(w,h,l),segments=seg,affect='EDGES',profile=.5)
    T=Matrix.Translation((x,y,z))@Matrix.Rotation(rot[1],4,'Y')@Matrix.Rotation(rot[0],4,'X')@Matrix.Rotation(rot[2],4,'Z')
    b.verts.index_update(); m.add([T@q.co for q in b.verts],[[q.index for q in f.verts] for f in b.faces],col); b.free(); return m
def rod(m,a,b,r0,r1,n,col,cap=(1,1)):
    a,b=Vector(a),Vector(b); q=(b-a).to_track_quat('Y','X').to_matrix(); L=(b-a).length; o=M(); loft(o,[(0,0,0,r0,r0),(0,L,0,r1,r1)],n,col,2,cap); return m.join(o,Matrix.Translation(a)@q.to_4x4())
OUT={}; SHOW={}
def obj(name,m,show=(0,0,0)): OUT[name]=m; SHOW[name]=show; return m

# ---------- боец. Рост 1,71 м вместе с каской ----------
U=camo(0x8a8f62,0x989a69,0x777e55,0xa69d72,0x8a8f62); VE=camo(0x636947,0x6d724f,0x5a6041); PO=camo(0x74794f,0x7e8258,0x6a6f49)
SKIN=camo(0xdba884,0xd5a07c); BOOT=0x7a5f3e; SOLE=0x33302b; GL=camo(0x43463c,0x4c4f44); BLK=0x24282c
HIP,KNEE,SHO,ELB,NECK=.86,.41,(.195,.52,-.0),.27,.576   # бедро 0.41, голень 0.45, плечо 0.27, шея 0.576 над тазом
t=M()
loft(t,[(0,-.09,0,.10,.085),(0,-.04,.005,.155,.12),(0,.05,.005,.165,.125),(0,.12,0,.15,.115)],12,U,2.6)
loft(t,[(0,.11,0,.15,.115),(0,.22,0,.155,.115),(0,.36,0,.185,.125),(0,.47,.005,.19,.118),(0,.54,.01,.13,.09),(0,.57,.01,.075,.07)],12,U,2.5)
loft(t,[(0,.54,.005,.072,.07),(0,.60,-.005,.06,.062),(0,.66,-.01,.056,.058)],10,SKIN)
loft(t,[(0,.565,.012,.10,.09),(0,.60,.008,.088,.085),(0,.612,.004,.07,.072)],10,camo(0x5c6242,0x69704a))   # воротник
for s in (-1,1): loft(t,[(s*.10,.50,.005,.06,.075),(s*.195,.50,0,.07,.075)],8,U)
v=M()
loft(v,[(0,.055,.005,.178,.137),(0,.10,.005,.178,.137)],12,VE,2.6)                                              # ремень
loft(v,[(0,.16,0,.172,.142),(0,.20,0,.186,.152),(0,.40,0,.186,.152),(0,.485,.0,.15,.142),(0,.50,0,.13,.128)],12,VE,3.2)  # бронежилет
for x in (-.095,0,.095):
    bb(v,x,.225,-.168,.082,.135,.05,PO,.18); bb(v,x,.27,-.172,.086,.05,.056,VE,.2); bb(v,x,.318,-.160,.055,.05,.026,BLK,.2)
bb(v,0,.40,-.155,.20,.07,.03,PO,.2); bb(v,.035,.40,-.172,.10,.045,.012,0x8f8862,.2)
bb(v,-.115,.41,-.158,.055,.13,.045,BLK,.2); rod(v,(-.13,.47,-.158),(-.15,.72,-.12),.005,.003,5,BLK)                   # рация
for s in (-1,1): bb(v,s*.115,.515,0,.055,.03,.24,VE,.3); bb(v,s*.188,.24,.0,.045,.16,.16,PO,.2)
bb(v,-.17,.02,-.07,.075,.12,.10,PO,.2); bb(v,.165,.01,.06,.08,.15,.12,PO,.2); bb(v,.0,.04,.15,.17,.10,.06,PO,.25)
bb(v,0,.33,.205,.27,.33,.13,PO,.22); bb(v,0,.25,.285,.20,.14,.05,VE,.25); bb(v,0,.42,.278,.19,.06,.035,VE,.3); loft(v,[(-.15,.525,.21,.045,.045),(.15,.525,.21,.045,.045)],3,VE) if 0 else None
rod(v,(-.15,.525,.205),(.15,.525,.205),.048,.048,9,camo(0x8f8862,0x9a936b))                                              # коврик
va=M(); loft(va,[(0,.335,0,.1885,.1545),(0,.362,0,.1885,.1545)],12,0xffffff,3.2,(0,0)); bb(va,0,.33,.274,.12,.055,.012,0xffffff,.2)
# голова: начало в основании шеи
f=M()
loft(f,[(0,.03,-.030,.045,.050),(0,.055,-.035,.062,.072),(0,.10,-.022,.074,.092),(0,.16,-.012,.080,.10),(0,.21,-.005,.080,.10),(0,.25,0,.06,.08)],12,SKIN,2.3)
bb(f,0,.112,-.119,.026,.042,.034,0xd1966f,.25,(-.35,0,0)); bb(f,0,.076,-.112,.040,.010,.012,0xb0705a,.3)
loft(f,[(0,.022,-.032,.047,.054),(0,.05,-.037,.0655,.0775),(0,.074,-.032,.0705,.0835)],12,camo(0x5b3f28,0x674a30),2.3,(1,0))    # борода
for s in (-1,1): bb(f,s*.018,.0885,-.119,.036,.014,.018,0x4f3622,.3,(0,0,s*-.25)); bb(f,s*.080,.115,.0,.018,.045,.03,0xcf9a76,.3)
h=M()
R=[(0,.135,.012,.103,.122),(0,.165,.008,.112,.130),(0,.205,.006,.110,.127),(0,.238,.006,.094,.108),(0,.262,.008,.062,.072),(0,.274,.01,.02,.024)]
loft(h,R,14,camo(0x82885d,0x8e9365,0x757b4f),2.15); bb(h,0,.158,-.120,.13,.012,.03,0x565b3c,.3,(.15,0,0))
for s in (-1,1):
    bb(h,s*.106,.17,.01,.018,.022,.11,BLK,.25); bb(h,s*.099,.105,.008,.036,.075,.062,0x3b4038,.3); rod(h,(s*.085,.13,-.05),(s*.045,.035,-.055),.005,.005,5,0x3a3a34)
rod(h,(-.095,.085,-.02),(-.045,.068,-.125),.004,.004,5,BLK); bb(h,0,.212,-.125,.036,.04,.02,BLK,.2)
bb(h,0,.137,-.104,.128,.038,.030,0x20262b,.35); bb(h,0,.137,-.117,.108,.026,.012,0x35505e,.3)                   # очки
bb(h,0,.19,.128,.075,.05,.03,0x4a4f38,.2)
ha=M(); loft(ha,[(0,.176,.0075,.1135,.1315),(0,.196,.0063,.1130,.1305)],14,0xffffff,2.15,(0,0))
ua=M(); loft(ua,[(0,.055,0,.035,.04),(0,.03,0,.062,.066),(0,-.03,0,.064,.066),(0,-.12,0,.056,.058),(0,-.23,0,.05,.052),(0,-.285,0,.044,.046),(0,-.305,0,.02,.02)],9,U)
uaa=M(); loft(uaa,[(0,-.10,0,.0605,.0625),(0,-.145,0,.0570,.0590)],9,0xffffff,2,(0,0))
fa=M(); loft(fa,[(0,.03,0,.03,.03),(0,0,0,.05,.051),(0,-.08,0,.05,.052),(0,-.19,0,.038,.04)],9,U); bb(fa,0,-.005,.045,.07,.09,.03,PO,.3)
loft(fa,[(0,-.18,0,.041,.043),(0,-.215,0,.036,.036)],8,GL); bb(fa,0,-.255,0,.042,.085,.085,GL,.25)
for i in range(4): z=-.033+i*.022; bb(fa,-.006,-.300,z,.03,.045,.019,GL,.25); bb(fa,-.030,-.305,z,.032,.022,.018,GL,.25)
bb(fa,-.012,-.262,-.052,.024,.06,.024,GL,.25,(.5,0,.2))
th=M(); loft(th,[(0,.07,0,.05,.055),(0,.03,0,.088,.098),(0,-.06,0,.092,.102),(0,-.20,-.002,.078,.085),(0,-.36,-.002,.062,.066),(0,-.42,0,.058,.062),(0,-.46,0,.03,.03)],10,U,2.2)
bb(th,.088,-.18,.005,.035,.15,.12,camo(0x6d724e,0x787c55),.2); bb(th,.092,-.12,.005,.04,.04,.125,PO,.25)
sh=M(); loft(sh,[(0,.045,0,.03,.03),(0,0,0,.060,.064),(0,-.09,.008,.062,.07),(0,-.22,.006,.052,.058),(0,-.27,.004,.058,.062),(0,-.29,.004,.05,.054)],10,U,2.2)
bb(sh,0,-.005,-.058,.095,.13,.035,PO,.3); bb(sh,0,-.005,-.074,.06,.08,.02,VE,.3)
loft(sh,[(0,-.27,.006,.05,.054),(0,-.35,.008,.047,.055),(0,-.385,.0,.040,.048)],10,camo(BOOT,0x6f5537),2.2)
fo=M(); A=Matrix.Translation((0,.36,0)); q=M()                                                # ступня: начало в щиколотке
loft(q,[(0,-.33,.004,.040,.046),(0,-.36,.0,.050,.060),(0,-.40,-.01,.052,.075)],10,camo(BOOT,0x6f5537),2.2)
loft(q,[(0,-.424,-.045,.050,.135),(0,-.40,-.045,.052,.137),(0,-.372,-.035,.044,.118),(0,-.352,-.012,.034,.07)],12,camo(BOOT,0x846844),2.5)
loft(q,[(0,-.45,-.045,.051,.137),(0,-.424,-.045,.054,.142)],12,SOLE,2.5); fo.join(q,A)
for n,m in dict(torso=t,vest=v,vestA=va,face=f,helm=h,helmA=ha,uarm=ua,uarmA=uaa,farm=fa,thigh=th,shin=sh,foot=fo).items(): obj('s_'+n,m)

# ---------- дробовик: начало у задней части коробки, ствол в -z ----------
g=M(); K=camo(0x2a3036,0x30363d); W=camo(0x8a5f3a,0x7d5533,0x946841)
bb(g,0,0,-.03,.042,.062,.24,K,.15); bb(g,.0215,.008,-.04,.004,.022,.07,0x14181b,0); bb(g,0,.036,-.03,.016,.012,.20,0x1d2226,.2)
rod(g,(0,.014,-.14),(0,.014,-.675),.0125,.0115,10,K); rod(g,(0,-.016,-.14),(0,-.016,-.60),.0135,.0135,10,0x363d44); rod(g,(0,-.016,-.60),(0,-.016,-.615),.016,.016,10,0x1d2226)
bb(g,0,-.0,-.585,.022,.045,.014,K,.2); bb(g,0,.031,-.66,.005,.012,.012,0xe8e2cc,.2)
loft(g,[(0,-.016,-.27,.026,.026),(0,-.016,-.285,.030,.029),(0,-.016,-.43,.030,.029),(0,-.016,-.445,.025,.025)],10,W,2.4,axis='z')
for i in range(5): loft(g,[(0,-.016,-.300-i*.028,.0315,.0305),(0,-.016,-.306-i*.028,.0315,.0305)],10,0x5e3f25,2.4,axis='z')
loft(g,[(0,-.012,.07,.019,.028),(0,-.035,.13,.018,.026),(0,-.045,.17,.018,.034),(0,-.052,.31,.021,.060)],9,W,2.6,axis='z'); loft(g,[(0,-.052,.31,.022,.062),(0,-.052,.328,.021,.058)],9,0x201c1a,2.6,axis='z')
for a,b in (((0,-.03,.0),(0,-.062,-.012)),((0,-.062,-.012),(0,-.062,-.055)),((0,-.062,-.055),(0,-.03,-.065))): rod(g,a,b,.004,.004,5,K)
rod(g,(0,-.032,-.03),(0,-.055,-.036),.003,.003,4,0x9aa3ab)
bb(g,-.024,.004,-.03,.006,.045,.15,0x1d2226,.2)
for i in range(5): z=-.088+i*.028; rod(g,(-.034,-.022,z),(-.034,.018,z),.0095,.0095,8,0xc0392b); rod(g,(-.034,-.030,z),(-.034,-.020,z),.0103,.0103,8,0xd9b04a)
obj('shotgun',g,(1.2,1.0,0))

# ---------- дрон 5 дюймов. Моторы в (±.08, ±.08), 226 мм по диагонали ----------
d=M(); CF=camo(0x23282d,0x2a2f35,0x1f2428); AL=0x9aa5ae; OR=camo(0xf0662a,0xe65b22); PCB=0x1c5b3f
def plate(m,pts,y,h,col):
    n=len(pts); A=sum(pts[i][0]*pts[(i+1)%n][1]-pts[(i+1)%n][0]*pts[i][1] for i in range(n)); pts=pts[::-1] if A>0 else pts   # грани наружу
    vs=[(x,y,z) for x,z in pts]+[(x,y+h,z) for x,z in pts]; m.add(vs,[list(range(n))[::-1],list(range(n,2*n))]+[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],col)
plate(d,[(-.017,-.052),(.017,-.052),(.022,-.03),(.022,.045),(.015,.062),(-.015,.062),(-.022,.045),(-.022,-.03)],-.0075,.002,CF)
plate(d,[(-.014,-.048),(.014,-.048),(.016,-.02),(.016,.055),(.010,.068),(-.010,.068),(-.016,.055),(-.016,-.02)],.0195,.002,CF)
for sx in (-1,1):
    for sz in (-1,1):
        A=Matrix.Translation((0,0,0)); u=Vector((sx,0,sz)).normalized(); w=Vector((-u.z,0,u.x)); P=lambda a,b:(u*a+w*b)
        plate(d,[tuple(P(a,b).xz) for a,b in ((.012,-.0085),(.05,-.0062),(.098,-.0062),(.106,-.0125),(.118,-.0125),(.1255,-.006),(.1255,.006),(.118,.0125),(.106,.0125),(.098,.0062),(.05,.0062),(.012,.0085))],-.0055,.005,CF)
        x,z=sx*.08,sz*.08
        loft(d,[(x,-.0005,z,.0125,.0125),(x,.0025,z,.0125,.0125)],12,AL); loft(d,[(x,.0025,z,.0095,.0095),(x,.0045,z,.0095,.0095)],12,0xc98a3a)
        loft(d,[(x,.0045,z,.0138,.0138),(x,.0125,z,.0138,.0138),(x,.0148,z,.0095,.0095)],14,lambda i:0xd8432f if i%2 and i<14 else 0xb93524); rod(d,(x,.0148,z),(x,.0215,z),.0032,.0028,6,0xd8dde2); loft(d,[(x,.0175,z,.005,.005),(x,.021,z,.0045,.0045)],6,0x3c4650)
        q=u*.03; e=u*.098
        for k,c in ((-.003,0xc0392b),(0,0x22262a),(.003,0xd6b13c)): rod(d,tuple(q+w*k+Vector((0,.0012,0))),tuple(e+w*k+Vector((0,.0012,0))),.0012,.0012,4,c)
        rod(d,(sx*.0135,-.0055,-.040 if sz<0 else .050),(sx*.0135,.0195,-.040 if sz<0 else .050),.0024,.0024,6,0xc64b2a)
        bb(d,*(u*.072+Vector((0,.0018,0))),.011,.0035,.020,0x1b5c44,.2,(0,math.atan2(u.x,u.z),0))
bb(d,0,.000,.004,.031,.0025,.031,PCB,.1); bb(d,0,.008,.004,.031,.0025,.031,0x20384f,.1); bb(d,0,.0035,.004,.017,.004,.017,0x15181b,.2); bb(d,0,.0115,.004,.010,.003,.010,0x15181b,.2); bb(d,0,.007,.035,.026,.009,.020,0x8e979f,.15)
for s in (-1,1): plate(d,[(s*.0125,-.066),(s*.0155,-.066),(s*.0155,-.038),(s*.0125,-.038)],-.004,.022,OR)      # крепление камеры
c=M(); bb(c,0,0,0,.021,.020,.017,0x1a1d20,.15); loft(c,[(0,0,-.008,.0085,.0085),(0,0,-.016,.0085,.0085),(0,0,-.018,.0070,.0070)],10,0x2c3136,axis='z'); loft(c,[(0,0,-.0181,.0058,.0058),(0,0,-.0186,.0045,.0045)],10,0x3f6f9c,axis='z'); d.join(c,Matrix.Translation((0,.008,-.052))@Matrix.Rotation(math.radians(25),4,'X'))
bb(d,0,.0385,.012,.036,.032,.076,lambda i:0x2f3a44,.10); bb(d,0,.0385,.012,.0368,.021,.052,0xf2c230,.04); bb(d,0,.0385,.012,.0374,.006,.052,0x20262b,.04)
for z in (-.008,.032): bb(d,0,.0365,z,.0392,.0385,.011,0x3a4046,.10)
rod(d,(.006,.040,.049),(.008,.026,.066),.0022,.0022,6,0xc0392b); rod(d,(-.002,.040,.049),(.002,.026,.066),.0022,.0022,6,0x1b1e21); bb(d,.005,.023,.068,.016,.009,.016,0xf2c230,.2)
bb(d,0,.013,.066,.022,.014,.012,OR,.2); rod(d,(0,.014,.070),(0,.052,.092),.0014,.0014,5,0x1b1e21); loft(d,[(0,.050,.091,.004,.004),(0,.054,.093,.0072,.0072),(0,.062,.096,.0072,.0072),(0,.066,.0975,.004,.004)],9,OR)
for s in (-1,1): rod(d,(s*.008,.006,.068),(s*.045,.018,.094),.0010,.0008,4,0x1b1e21)
bb(d,0,-.0095,-.0,.014,.004,.05,0x33393f,.2)
obj('racer',d,(2.2,1,0))
p=M(); R0=.0648                                                                              # винт с закруткой
loft(p,[(0,-.0025,0,.0062,.0062),(0,.0025,0,.0058,.0058)],9,0xf0662a)
for k in range(3):
    vs=[];fs=[]; T=Matrix.Rotation(k*2*pi/3,4,'Y')
    for i in range(6):
        r=i/5; x=.005+r*(R0-.005); ch=(.0065,.0125,.0148,.0140,.0112,.0055)[i]; an=math.radians(34-22*r); off=-.0018*r*r*3
        for q in (-.5,.5): a=ch*q; vs.append(T@Vector((x,-sin(an)*a,cos(an)*a+off))); 
    for i in range(5): a=i*2; fs+=[[a,a+1,a+3,a+2],[a+2,a+3,a+1,a]]
    p.add(vs,fs,lambda i:0xf47a3c if i<8 else 0xffd9a0)
obj('prop',p,(2.6,1,0))

# ---------- листва: заполняет коробку -0.5..0.5, чтобы укрытие совпадало с тем, что видно ----------
def leaves(m,seed,n,size,tones,box):
    r=random.Random(seed); T=BVHTree.FromPolygons(m.v,m.f); W=Vector(box); out=M()
    for i in range(n):
        a=r.random()*2*pi; u=r.uniform(-.75,1); dr=Vector((cos(a)*math.sqrt(1-u*u),u,sin(a)*math.sqrt(1-u*u))); hit=T.ray_cast(dr*2,-dr)
        if hit[0] is None: continue
        P,N=hit[0],hit[1]; P=Vector((P.x*W.x,P.y*W.y,P.z*W.z)); D=(N+Vector((r.uniform(-1,1),r.uniform(-.5,1),r.uniform(-1,1)))*.9).normalized(); S=D.cross(Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-1,1)))).normalized(); s=size*r.uniform(.6,1.2)
        q=[P-D*s*.25-S*s*.05,P+D*s*.28+S*s*.30,P+D*s*.80,P+D*s*.28-S*s*.30]; lim=lambda v:Vector([max(-.55,min(.55,v[k]/W[k])) for k in range(3)])
        t=r.choice(tones); out.add([lim(v) for v in q],[[0,1,2,3]],t)
    return out
def foliage(seed,box,tris,balls,bot=-.5):
    r=random.Random(seed); W=Vector(box); bm=bmesh.new()
    bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1)                                      # сердцевина: скруглённая коробка
    for q in bm.verts: n=q.co.normalized(); k=(abs(n.x)**7+abs(n.y)**7+abs(n.z)**7)**(-1/7); q.co=Vector((n.x*k*W.x*.462,n.y*k*W.y*.45,n.z*k*W.z*.462))
    for i in range(balls):
        a=2*pi*(i*.618+r.random()*.15); y=-.42+.88*((i+.5)/balls); k=(abs(cos(a))**4+abs(sin(a))**4)**(-1/4); rad=r.uniform(.14,.29)*min(W.x,W.y*1.3); q=max(0,1-max(0,y-.25)*1.5)
        px=max(-1,min(1,cos(a)*k*q))*(W.x/2-rad*.92); pz=max(-1,min(1,sin(a)*k*q))*(W.z/2-rad*.92); py=max(-W.y/2+rad*.8,min(W.y/2-rad*.92,y*W.y))
        bmesh.ops.create_icosphere(bm,subdivisions=2,radius=rad,matrix=Matrix.Translation((px,py,pz)))
    me=bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); ob=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(ob)
    a=ob.modifiers.new('r','REMESH'); a.mode='VOXEL'; a.voxel_size=min(W)*.055
    dg=bpy.context.evaluated_depsgraph_get(); e=bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.clear(); ob.data=e
    b2=ob.modifiers.new('d','DECIMATE'); b2.ratio=min(1,tris/ (2*len(e.polygons))); dg=bpy.context.evaluated_depsgraph_get(); e=bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); bpy.data.objects.remove(ob)
    m=M(); vs=[Vector([max(-.5,min(.5,q.co[k]/W[k])) for k in range(3)]) for q in e.vertices]
    def tone(i):
        c=sum((vs[j] for j in e.polygons[i].vertices),Vector())/len(e.polygons[i].vertices); k=.80+.26*(c.y+.5)+r.uniform(-.06,.06); return (k*.97+.03*(c.y+.5),k,k*.90)
    m.add(vs,[list(q.vertices) for q in e.polygons],tone); return m
LT=[(1.12,1.10,.86),(1.02,1.05,.88),(1.2,1.12,.8),(.94,1.0,.86)]
for i in range(3):
    m=foliage(11+i,(4,2.5,4),520,30); obj(f'leaf{i}',m,(4+i*1.4,1,0)); obj(f'sprig{i}',leaves(m,50+i,420,.40,LT,(4,2.5,4)),(4+i*1.4,1,0))
for i in range(2):
    m=foliage(31+i,(1.9,1.1,1.9),240,20); obj(f'bush{i}',m,(8.4+i*1.4,1,0)); obj(f'bushs{i}',leaves(m,70+i,190,.26,LT,(1.9,1.1,1.9)),(8.4+i*1.4,1,0))
# ствол: x и z в долях толщины коробки, y в долях высоты
for i,(tn,birch) in enumerate((((0x7a5a3c,0x6b4d32,0x87664a),0),((0x86705a,0x77624e,0x927c66),0),((0xe9e5da,0xddd8cb,0xf2efe6),1))):
    m=M(); r=random.Random(90+i); R=[(0,-.03,0,.74,.74),(0,.04,0,.56,.56),(.02,.14,0,.47,.47),(-.03,.4,.03,.44,.43),(.03,.7,-.02,.42,.42),(0,1.05,0,.40,.40)]
    loft(m,R,8,(lambda k:0x2f2c28 if birch and r.random()<.17 else r.choice(tn)),2.2)
    for k in range(3):
        a=k*2.1+i; y=.70+.08*k; o=M(); rod(o,(0,0,0),(cos(a)*2.0,2.6,sin(a)*2.0),.19,.12,5,r.choice(tn)); m.join(o,Matrix.Translation((cos(a)*.22,y,sin(a)*.22))@Matrix.Diagonal((1,.13,1,1)))
    obj(f'trunk{i}',m,(4+i,3,0))
m=M(); r=random.Random(3)                                                                       # поваленный ствол вдоль x: -0.5..0.5
o=M(); loft(o,[(0,-.5,0,.44,.44),(.02,-.44,0,.5,.49),(0,-.1,.02,.48,.47),(.01,.25,0,.46,.46),(0,.46,0,.42,.43),(0,.5,0,.36,.36)],10,lambda k:0xd9b883 if k>=50 else r.choice((0x75573a,0x67492f,0x826345,0x6f7a3f)),2.3); m.join(o,Matrix.Rotation(pi/2,4,'Z')); obj('log',m,(7,3,0))
# ---------- трава: пучки высотой 1 ----------
def tuft(seed,n,spread,w,c0,c1,bend):
    r=random.Random(seed); m=M()
    for i in range(n):
        a=r.random()*2*pi; d0=math.sqrt(r.random())*spread; x,z=cos(a)*d0,sin(a)*d0; b=r.random()*2*pi; H=r.uniform(.55,1); ww=w*r.uniform(.7,1.2); s=Vector((cos(b),0,sin(b)))*ww; l=Vector((-sin(b),0,cos(b)))*bend*H*r.uniform(.4,1.3); B=Vector((x,0,z)); mid=B+l*.35+Vector((0,H*.55,0)); top=B+l+Vector((0,H,0))
        mx=lambda t:tuple(c0[k]+(c1[k]-c0[k])*t for k in range(3)); m.add([B-s,B+s,mid+s*.75,mid-s*.75],[[0,1,2,3]],mx(.25)); m.add([mid-s*.75,mid+s*.75,top],[[0,1,2]],mx(.8))
    return m
obj('grass',tuft(1,6,.17,.020,(.62,.70,.55),(1.12,1.12,.85),.45),(0,3,0)); obj('stubble',tuft(2,5,.19,.009,(.78,.74,.66),(1.10,1.08,.95),.12),(1,3,0))
fl=M(); rod(fl,(0,0,0),(.05,.9,0),.006,.004,3,0xd8e0c8,(0,0))
for k in range(5): a=k*2*pi/5; fl.add([(.05,.92,0),(.05+cos(a-.5)*.055,.97,sin(a-.5)*.055),(.05+cos(a+.5)*.055,.97,sin(a+.5)*.055)],[[0,2,1]],0xffffff)
fl.add([(.05+cos(a)*.02,.985,sin(a)*.02) for a in (0,2.1,4.2)],[[0,2,1]],0xffe9a0); obj('flower',fl,(2,3,0))
# облако
m=foliage(77,(3,1,1.8),420,22); obj('cloud',m,(9,3,0))
for i,q in enumerate(m.f): y=sum(m.v[j].y for j in q)/len(q); k=min(1,max(0,(y+.5)*1.5)); m.c[i]=(.80+.20*k,.87+.13*k,.95+.05*k)

# ---------- затенение в углах (лучи) ----------
def pose(name):  # где стоит кусок бойца при расчёте тени
    P={'s_torso':[(0,HIP,0)],'s_vest':[(0,HIP,0)],'s_vestA':[(0,HIP,0)],'s_face':[(0,HIP+NECK,0)],'s_helm':[(0,HIP+NECK,0)],'s_helmA':[(0,HIP+NECK,0)],'s_uarm':[(s*.235,HIP+.50,0) for s in(-1,1)],'s_uarmA':[(s*.235,HIP+.50,0) for s in(-1,1)],'s_farm':[(s*.235,HIP+.50-ELB,0) for s in(-1,1)],'s_thigh':[(s*.095,HIP,0) for s in(-1,1)],'s_shin':[(s*.095,HIP-KNEE,0) for s in(-1,1)],'s_foot':[(s*.095,.09,0) for s in(-1,1)]}
    return P.get(name,[(0,0,0)])
DIRS=[Vector((cos(i*2.39996)*math.sqrt(1-((i+.5)/28)**2),(i+.5)/28,sin(i*2.39996)*math.sqrt(1-((i+.5)/28)**2))) for i in range(28)]
def occl(names):
    V=[];F=[]
    for n in names:
        for o in pose(n): k=len(V); V+=[q+Vector(o) for q in OUT[n].v]; F+=[[k+j for j in f] for f in OUT[n].f]
    return BVHTree.FromPolygons(V,F)
soldier=[n for n in OUT if n.startswith('s_')]; ST=occl(soldier); info={}
def bake(name):
    m=OUT[name]; body=name in soldier; fol=name.startswith(('leaf','bush','sprig')); T=ST if body else occl([name]) ; reach={True:.35}.get(body,.05 if name in('racer','prop','shotgun') else .35); off=Vector(pose(name)[0]) if body else Vector()
    noao=name in('grass','stubble','flower','prop','cloud') or name.startswith(('sprig','bushs')); P=[];N=[];C=[]
    for fi,q in enumerate(m.f):
        pts=[m.v[j] for j in q]; 
        n=Vector()
        for k in range(len(pts)): a,b=pts[k],pts[(k+1)%len(pts)]; n+=a.cross(b)
        if n.length<1e-12: continue
        n.normalize(); mid=sum(pts,Vector())/len(pts); cols=[]
        for v in pts:
            ao=1
            if not noao:
                o=v.lerp(mid,.12)+off+n*reach*.01; q3=n.to_track_quat('Y','X').to_matrix(); ao=0
                for d in DIRS: h=T.ray_cast(o,q3@d,reach); ao+=1 if h[0] is None else min(1,h[3]/reach)*.7
                ao/=len(DIRS); ao=.38+.62*ao
            cols.append(tuple(min(255,int(x*ao*(204 if fol else 255)+.5)) for x in m.c[fi]))   # листва: 204 = единица, цвет даёт игра
        for k in range(1,len(pts)-1):
            for j in (0,k,k+1):
                P.append(pts[j]); C.append(cols[j]); nn=n
                if name.startswith(('leaf','bush','sprig')): nn=(n*(.25 if 'sprig' in name or 'bushs' in name else .6)+Vector((pts[j].x*2,pts[j].y*1.2+.35,pts[j].z*2))*.7).normalized()
                if name in('grass','stubble','flower'): nn=(Vector((0,1,0))+n*(0 if name=='flower' else .25)).normalized()
                N.append(nn)
    P=np.array([tuple(q) for q in P]); s=float(abs(P).max()); pi16=np.round(P/s*32767).astype('<i2'); n8=np.round(np.array([tuple(q) for q in N])*127).astype('i1'); c8=np.clip(np.array(C),0,255).astype('u1')
    rec=np.concatenate([pi16.view('u1').reshape(len(P),6),n8.view('u1'),c8],1); uq,ix=np.unique(rec,axis=0,return_inverse=True); ix=ix.reshape(-1); assert len(uq)<65536
    info[name]=dict(n=len(uq),i=len(ix),s=s); return uq[:,:6].tobytes()+uq[:,6:9].tobytes()+uq[:,9:12].tobytes()+ix.astype('<u2').tobytes(), C
blob=b''; COL={}
for n in OUT:
    b,COL[n]=bake(n); info[n]['o']=len(blob); blob+=b+b'\0'*(-len(b)%4); print(f"{n:9s} треугольников {info[n]['i']//3}")
open(os.path.join(HERE,'..','models.js'),'w').write('// Собрано из blender/build.py, руками не править\nwindow.MODELS={info:'+json.dumps(info,separators=(',',':'))+',data:"'+base64.b64encode(blob).decode()+'"};\n')
# ---------- файл Blender с теми же моделями ----------
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
mat=bpy.data.materials.new('цвет вершин'); 
try: mat.use_nodes=True
except Exception: pass
nt=mat.node_tree; at=nt.nodes.new('ShaderNodeVertexColor'); at.layer_name='Col'; bs=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]; nt.links.new(at.outputs[0],bs.inputs[0]); bs.inputs['Roughness'].default_value=.85
lin=lambda c:tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)
for n,m in OUT.items():
    me=bpy.data.meshes.new(n); me.from_pydata([(q.x,-q.z,q.y) for q in m.v],[],m.f); ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); me.materials.append(mat)
    for i,q in enumerate(me.polygons):
        c=m.c[i]; c=(.5*c[0],.66*c[1],.3*c[2]) if n.startswith(('leaf','bush','sprig','grass')) else c
        for l in q.loop_indices: ca.data[l].color=(*lin(c),1)
    for k,o in enumerate(pose(n)): ob=bpy.data.objects.new(n+('' if k==0 else '_2'),me); s=SHOW[n]; ob.location=(s[0]+o[0],-(s[2]+o[2]),s[1]+o[1]); bpy.context.scene.collection.objects.link(ob)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'models.blend'),compress=True)
print('models.js',os.path.getsize(os.path.join(HERE,'..','models.js'))//1024,'КБ')
