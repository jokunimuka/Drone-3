# Предметы на поле и в посадке: тюк соломы, навес с мешками, дом, столб. Запуск: python props.py [размер картинки] -> ../assets/props.glb
# Размеры совпадают с коробками в правилах: тюк 1,9 x 1,25 x 1,6, навес 6 x 4,6 (крыша на 2,15), дом 9 x 7, столб 8,5. Начало: середина на земле.
# Фотографии (CC0, polyhaven.com) лежат в PH: reed_roof_03, wood_planks_grey, plastered_wall_04, clay_roof_tiles_03.
from kit import *
import random
PH=os.environ.get('PH','/tmp/w/ph'); f=lambda n:f'{PH}/{n}_diff_1k.jpg'
s=Nodes('straw'); a_=s.noise(75,5,.7,(.07,1,1),(.0,.12,.05)); b_=s.noise(95,5,.7,(.10,1,1),(.0,-.5,.45),3); c_=s.noise(85,4,.7,(1,.10,1),(.3,0,.2),5); h_=s.math('MAXIMUM',s.math('MAXIMUM',a_,s.math('MULTIPLY',b_,.98)),s.math('MULTIPLY',c_,.96)); big_=s.noise(3,4,.6,off=2); q_=s.step(h_,.46,.70); c=s.mix(q_,(.17,.105,.038),s.mix(big_,(.50,.36,.150),(.66,.52,.27))); s.done('straw',s.mix(s.math('MULTIPLY',s.cavity(.10),.6),c,(.13,.08,.03)),.93,0.0,q_,.012,.010)
plain('strand',(.46,.33,.14),(.62,.47,.22),.9,2,10,dirty=.2); plain('twine',(.10,.20,.42),(.14,.27,.52),.7,3,6,dirty=.2)
plain('bag',(.24,.19,.115),(.34,.275,.17),.95,4,6,scale=120,bump=1.1,dirt=(.07,.05,.03),dirty=.9); plain('bag2',(.15,.155,.095),(.215,.215,.135),.95,5,6,scale=120,bump=1.1,dirt=(.07,.05,.03),dirty=.9)
plain('log',(.075,.052,.034),(.155,.115,.080),.92,6,10,scale=26,st=(1,1,1),bump=1.3,dirt=(.03,.022,.015),dirty=.9); plain('cutw',(.30,.21,.12),(.40,.29,.17),.85,7,8,dirty=.5); plain('earth',(.085,.060,.038),(.150,.108,.070),.98,8,14,scale=30,bump=1.6,dirt=(.05,.035,.022)); plain('moss',(.055,.080,.022),(.115,.140,.045),.98,9,10,scale=50,bump=1.4)
photo('plank',[f('wood_planks_grey'),f('wood_planks_grey')],1.2,(.72,.62,.50),.85,10,(.05,.04,.03),.8,8); paint('green',(.045,.060,.026),(.066,.085,.038),11,6,.65,1.2,.5,dusty=.6); plain('steel',(.06,.06,.06),(.11,.105,.10),.5,12,6,.7)
photo('plaster',[f('plastered_wall_04')]*2,3.2,(.92,.90,.82),.9,13,(.20,.16,.11),.6,30); photo('tile',[f('clay_roof_tiles_03')]*2,2.4,(.95,.72,.62),.85,14,(.08,.05,.035),.6,30); plain('base',(.16,.155,.145),(.24,.235,.22),.9,15,30); plain('win',(.010,.014,.018),(.02,.026,.03),.12,16,20,dirty=.2); plain('frame',(.42,.44,.42),(.56,.58,.55),.7,17,20,dirty=.6); plain('blue',(.05,.13,.22),(.07,.18,.29),.7,18,20,dirty=.6); plain('chim',(.26,.11,.07),(.34,.16,.10),.95,19,20)
plain('polew',(.11,.092,.075),(.20,.17,.14),.92,20,14,scale=30,st=(1,1,.06),bump=1.2); plain('insul',(.55,.55,.52),(.66,.66,.62),.25,21,6,dirty=.3)
rnd=random.Random(7); U=rnd.uniform
def hsh(p,k=1): return sin(p.x*3.1*k+1.3)*cos(p.y*4.3*k+p.z*2.7*k)+.5*sin(p.z*7.7*k+p.x*5.1*k)+.35*cos(p.y*11*k-p.x*8*k)
def lump(name,x,y,z,w,h,l,m,part,cuts,amp,rot=None,sq=6,flat=None,k=1):  # мягкий комок: скруглённая коробка с неровностями
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=cuts,use_grid_fill=True)
    for v in bm.verts:
        c=v.co; q=(abs(c.x)**sq+abs(c.y)**sq+abs(c.z)**sq)**(1/sq); c/=q; v.co=Vector((c.x*w/2,c.y*h/2,c.z*l/2)); n=v.co.normalized(); v.co+=n*hsh(v.co+Vector((x*1.7,y*2.3,z*1.1)),k)*amp
    bmesh.ops.transform(bm,matrix=Matrix.Translation((x,y,z))@(rot or Matrix()),verts=bm.verts); return mk(name,bm,m,part,bev=0)
def strands(part,n,pt,L=(.05,.16),m='strand',w=.004):
    bm=bmesh.new()
    for _ in range(n):
        p,nn=pt(); d=(nn*U(.2,1)+Vector((U(-1,1),U(-1,.6),U(-1,1)))*.9).normalized(); s=d.cross(Vector((U(-1,1),U(-1,1),U(-1,1)))).normalized()*w*U(.7,1.6); l=U(*L); q=p+d*l*.5+nn*l*.12; e=p+d*l; bm.faces.new([bm.verts.new(c) for c in(p-s,p+s,q+s*.8,q-s*.8)]); bm.faces.new([bm.verts.new(c) for c in(q-s*.8,q+s*.8,e+s*.2,e-s*.2)])
    me=mk('strands',bm,m,part,bev=0)
# ---------- тюк ----------
B='bale'; lump('b',0,.625,0,1.90,1.25,1.60,'straw',B,9,.020,None,9,k=3)
for x in(-.55,0,.55): # верёвки вдавлены в солому
    P=[Vector((x+.01*sin(i*1.7),.625+.633*math.copysign(abs(sin(a))**.24,sin(a)),.808*math.copysign(abs(cos(a))**.24,cos(a)))) for i,a in enumerate([k*2*pi/40+.001 for k in range(41)])]; mk('tw',loft([[p+Vector((.006*cos(q*pi/3),0,0))+(p-Vector((x,.625,0))).normalized()*.006*sin(q*pi/3) for q in range(6)] for p in P]),'twine',B,bev=0)
def pb():
    s=rnd.choice([0,0,1,2,2]); a,b=U(-.92,.92),U(-.92,.92); q=rnd.choice((-1,1))
    return [(Vector((q*.94,.625+a*.6,b*.78)),Vector((q,0,0))),(Vector((a*.93,1.24,b*.78)),Vector((0,1,0))),(Vector((a*.93,.625+b*.6,q*.79)),Vector((0,0,q)))][s]
strands(B,1100,pb); strands(B,260,lambda:((lambda a,r:(Vector((cos(a)*r*1.15,.012,sin(a)*r)),Vector((cos(a)*.6,.2,sin(a)*.6))))(U(0,6.28),U(.92,1.35))),(.08,.22))
# ---------- навес ----------
H='hut'
def logz(x,y,z0,z1,r,m='log',ax=0,part=H): # бревно вдоль z (ax=0) или x
    L=z1-z0; T=axis((x,y,z0),(0,0,1)) if ax==0 else axis((z0,y,x),(1,0,0)); s=U(0,9); mk('log',lathe([(0,0),(r*.96,0),(r,.02)]+[(r*(1+.05*sin(i*2.1+s)),L*i/7) for i in range(1,7)]+[(r*.97,L-.02),(r*.92,L),(0,L)],12,T,lambda i:1+.05*sin(i*1.9+s)),m,part,bev=0,smooth=60)
    for e,q in((0,-1),(L,1)): mk('cut',lathe([(0,.004),(r*.86,.004),(r*.86,-.01)],12,axis((x,y,z0+e),(0,0,q)) if ax==0 else axis((z0+e,y,x),(q,0,0))),'cutw',part,bev=0)
for x in(-2.8,2.8):
    for z in(-2.1,2.1): s=U(0,6); mk('post',lathe([(.150,-.1),(.140,.1),(.128,1.0),(.122,2.18),(0,2.18)],14,Matrix.Translation((x,0,z)),lambda i:1+.05*sin(i*1.7+s)),'log',H,bev=0,smooth=60); mk('wedge',cyl((x,1.62,z),(x*.86,2.13,z),.05,8),'log',H,bev=0)
for z in(-2.1,0,2.1): logz(z,2.235,-3.02,3.02,.085,ax=1)
for i in range(31): logz(-2.92+i*.1945,2.385+U(-.012,.012),-2.38+U(-.10,.08),2.34+U(-.08,.12),.095+U(-.008,.008))
bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=26,y_segments=20,size=1)   # земля сверху
for v in bm.verts: x,z=v.co.x,v.co.y; e=max(abs(x),abs(z)); v.co=Vector((x*2.86,2.455+.17*(1-e**5)+.03*hsh(Vector((x*3,0,z*3)),1.4)*(1-e**8)-(.03 if e>.98 else 0),z*2.22))
mk('sod',bm,'earth',H,bev=0)
def tuftpt(): x,z=U(-2.7,2.7),U(-2.05,2.05); return Vector((x,2.60-.12*max(abs(x)/2.8,abs(z)/2.2)**5,z)),Vector((0,1.6,0))
strands(H,1500,tuftpt,(.10,.30),'moss',.007); strands(H,300,tuftpt,(.10,.26),'strand',.005)
def bags(x0,x1,z0,z1,h,seed):
    n=6; bh=h/n+.012
    for k in range(n):
        y=(k+.5)*h/n; row=0; z=z0+.15
        while z<z1:
            x=x0+(0 if (k+row)%2 else -.0)+(.27 if (k+row)%2 else 0)
            if (k+row)%2: lump('bag',x0+.14,y,z,.30,bh*1.15,.31,rnd.choice(['bag','bag','bag2']),H,3,.007,Matrix.Rotation(U(-.05,.05),4,'Y'),3.2,k=4)
            while x<x1-.2:
                w=min(.545,x1-x); lump('bag',x+w/2,y+U(-.008,.008),z+U(-.012,.012),w*1.03,bh*1.16,.325,rnd.choice(['bag','bag','bag','bag2']),H,3,.008,Matrix.Rotation(U(-.05,.05),4,'Y')@Matrix.Rotation(U(-.03,.03),4,'Z'),3.2,k=4); x+=.545
            z+=.30; row+=1
bags(-3.0,3.0,-2.5,-1.9,1.1,1); bags(-1.2,1.2,1.9,2.5,1.1,2)
# вещи у задней стены
def crate(x,y,z,w,h,l,r=0): R=Matrix.Rotation(r,4,'Y'); mk('crate',box(x,y+h/2,z,w,h,l,R),'green',H,bev=.006); [mk('slat',box(x,y+h/2,z,w*1.0+.02,.055,l+.02,R)@Matrix() if 0 else box(x,y+q*h,z,w+.022,.05,l+.022,R),'green',H,bev=.005) for q in(.18,.82)]; mk('lock',box(x,y+h*.72,z+l/2+.014 if not r else z,.05,.07,.012,R),'steel',H,bev=.002)
crate(-2.2,0,-1.62,.92,.30,.42,.05); crate(-2.15,.30,-1.60,.86,.28,.40,-.10); crate(1.9,0,-1.60,.80,.32,.44,.12); mk('jerry',box(1.18,.235,-1.68,.17,.47,.35,Matrix.Rotation(.2,4,'Y')),'green',H,bev=.03,seg=3); mk('jh',box(1.18,.49,-1.68,.03,.03,.20,Matrix.Rotation(.2,4,'Y')),'green',H,bev=.008); lump('pack',2.45,.24,-1.35,.36,.48,.28,'bag2',H,4,.015,Matrix.Rotation(-.25,4,'X'),3.5,k=2)
# ---------- дом ----------
S='house'; hh=3.4; o=mk('walls',prism([(-3.5,0),(-3.5,hh),(0,5.75),(3.5,hh),(3.5,0)],-4.5,4.5),'plaster',S,bev=.02); mk('foot',box(0,.22,0,9.12,.46,7.12),'base',S,bev=.03)
for q in(-1,1): a=math.atan2(5.75-hh,3.5); L=3.5/cos(a)+.55; mk('roof',box(0,(5.75+hh)/2+.09-.12,q*1.90,10.0,.14,L,Matrix.Rotation(q*a,4,'X')),'tile',S,bev=.02)
mk('ridge',cyl((-5.0,5.86,0),(5.0,5.86,0),.13,12),'tile',S,bev=0)
def window(x,y,z,nx,nz):
    d=lambda u,v,o_:(x+nz*u+nx*o_,y+v,z+nx*u+nz*o_); W=lambda u,v,w,h,o_,t:box(*d(u,v,o_),abs(nz)*w+abs(nx)*t,h,abs(nx)*w+abs(nz)*t)
    mk('w',W(0,0,1.05,1.30,.0,.06),'win',S,bev=0); [mk('wf',W(u,0,.09,1.42,.03,.10),'frame',S,bev=.01) for u in(-.55,0,.55)]; [mk('wf',W(0,v,1.18,.08,.026,.10),'frame',S,bev=.01) for v in(-.68,.25,.68)]; mk('sill',W(0,-.76,1.35,.07,.08,.22),'frame',S,bev=.01); [mk('sh',W(u*.88,0,.50,1.42,.03,.05),'blue',S,bev=.01) for u in(-1,1)]
for x in(-3,-.2,3): window(x,1.75,3.5,0,1)
for x in(-3,3): window(x,1.75,-3.5,0,-1)
for z in(-1.6,1.6): window(4.5,1.75,z,1,0); window(-4.5,1.75,z,-1,0)
mk('door',box(0,1.25,-3.53,1.0,2.1,.10),'blue',S,bev=.01); mk('porch',box(0,.12,-4.0,1.8,.26,1.0),'base',S,bev=.02); mk('ch',box(2.4,5.6,.9,.62,1.7,.62),'chim',S,bev=.02); mk('chc',box(2.4,6.48,.9,.76,.10,.76),'base',S,bev=.02)
# ---------- столб ----------
P='pole'; s=1; mk('pole',lathe([(.19,-.2),(.180,.3),(.165,3),(.150,6),(.135,8.45),(.10,8.5),(0,8.5)],16,None,lambda i:1+.03*sin(i*2.3)),'polew',P,bev=0,smooth=60); mk('arm',box(0,7.9,0,.11,.13,2.6),'polew',P,bev=.012); [mk('br',cyl((0.05,7.25,0),(.05,7.86,q*.72),.022,8),'steel',P,bev=0) for q in(-1,1)]
for z in(-1.18,-.45,.45,1.18): mk('pin',cyl((0,7.95,z),(0,8.06,z),.012,8),'steel',P,bev=0); mk('ins',lathe([(0,0),(.028,0),(.052,.012),(.050,.030),(.028,.040),(.046,.052),(.044,.072),(.022,.085),(.030,.105),(.026,.125),(0,.13)],14,Matrix.Translation((0,8.02,z))),'insul',P,bev=0)
[mk('band',lathe([(.150,0),(.160,.004),(.160,.05),(.150,.054)],16,Matrix.Translation((0,y,0))),'steel',P,bev=0) for y in(7.80,7.22)]; mk('num',box(-.172,1.9,0,.01,.16,.22),'insul',P,bev=.002)
if __name__=='__main__': finish('props.glb','bale',q=84,ao=24,samples=4,off={'hut':(8,0,0),'house':(22,0,0),'pole':(34,0,0)},uvk={'bale':1.6,'house':.45,'pole':.7})
