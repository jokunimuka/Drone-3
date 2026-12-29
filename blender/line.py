# Окопное хозяйство посадки: блиндаж, перекрытая щель, мешки, ящики. Запуск: python line.py [размер картинки] -> ../assets/line.glb
# y=0 уровень земли. Блиндаж: яма 4 x 2,6 на глубину 1,3, вход со стороны +z. Щель: перекрытие 2,2 x 2,2 над окопом, окоп идёт вдоль x.
# Земля в игре неровная, поэтому насыпь уходит ниже нуля на 0,4 м.
import os,sys
os.environ.setdefault('PH','/tmp/w/ph'); from kit import *
import random
PH=os.environ['PH']; rnd=random.Random(11); U=rnd.uniform
plain('log',(.075,.052,.034),(.155,.115,.080),.92,6,10,scale=26,st=(1,1,1),bump=1.3,dirt=(.03,.022,.015),dirty=.9); plain('cutw',(.30,.21,.12),(.40,.29,.17),.85,7,8,dirty=.5)
plain('earth',(.075,.052,.033),(.150,.108,.070),.98,8,16,scale=30,bump=1.8,dirt=(.045,.032,.020)); plain('bag',(.24,.19,.115),(.34,.275,.17),.95,4,6,scale=120,bump=1.1,dirt=(.07,.05,.03),dirty=.9); plain('bag2',(.15,.155,.095),(.215,.215,.135),.95,5,6,scale=120,bump=1.1,dirt=(.07,.05,.03),dirty=.9)
photo('plank',[PH+'/wood_planks_grey_diff_1k.jpg']*2,1.2,(.72,.62,.50),.85,10,(.05,.04,.03),.8,8); paint('green',(.045,.060,.026),(.066,.085,.038),11,6,.65,1.2,.5,dusty=.7); plain('steel',(.06,.06,.06),(.11,.105,.10),.5,12,6,.7); plain('film',(.020,.021,.020),(.045,.046,.043),.38,15,6,dirt=(.12,.09,.06),dirty=.8); plain('cloth',(.050,.060,.032),(.085,.095,.050),.95,16,8,scale=60,bump=1.2)
plain('straw',(.30,.22,.10),(.45,.34,.16),.95,17,10,dirty=.4); plain('grass',(.055,.080,.022),(.115,.140,.045),.98,9,10); plain('white',(.5,.5,.46),(.6,.6,.56),.6,18,8,dirty=.6); plain('brass',(.35,.22,.07),(.50,.33,.12),.35,19,6,1.0)
def hsh(p,k=1): return sin(p.x*3.1*k+1.3)*cos(p.y*4.3*k+p.z*2.7*k)+.5*sin(p.z*7.7*k+p.x*5.1*k)+.35*cos(p.y*11*k-p.x*8*k)
def lump(x,y,z,w,h,l,m,part,cuts=3,amp=.008,ry=0,rz=0,sq=3.2,k=4):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=cuts,use_grid_fill=True)
    for v in bm.verts: c=v.co; q=(abs(c.x)**sq+abs(c.y)**sq+abs(c.z)**sq)**(1/sq); c/=q; v.co=Vector((c.x*w/2,c.y*h/2,c.z*l/2)); n=v.co.normalized(); v.co+=n*hsh(v.co+Vector((x*1.7,y*2.3,z*1.1)),k)*amp
    bmesh.ops.transform(bm,matrix=Matrix.Translation((x,y,z))@Matrix.Rotation(ry,4,'Y')@Matrix.Rotation(rz,4,'Z'),verts=bm.verts); mk('lump',bm,m,part,bev=0)
def log(a,b,r,part,cut=True):
    a,b=Vector(a),Vector(b); L=(b-a).length; s=U(0,9); T=axis(a,b-a); mk('log',lathe([(0,0),(r*.94,0),(r,.02)]+[(r*(1+.05*sin(i*2.1+s)),L*i/6) for i in range(1,6)]+[(r*.97,L-.02),(r*.9,L),(0,L)],10,T,lambda i:1+.06*sin(i*1.9+s)),'log',part,bev=0,smooth=60)
    if cut:
        for e,d in((a,a-b),(b,b-a)): d=d.normalized(); mk('cut',lathe([(0,.005),(r*.84,.005),(r*.84,-.01)],10,axis(e,d)),'cutw',part,bev=0)
def mound(part,hx,z0,z1,top,skirt,flat,seed,front=None):    # насыпь: ровный верх, склоны до земли; спереди обрезана
    bm=bmesh.new(); nx,nz=34,26; V=[]
    for j in range(nz+1):
        for i in range(nx+1):
            u,v=i/nx*2-1,j/nz; x=u*(hx+skirt); z=(z0-skirt)+(z1-(z0-skirt))*v; dx=max(0,abs(x)-hx*flat)/(hx+skirt-hx*flat); dz=max(0,(z0+.5-z))/(skirt+.5); d=min(1,math.hypot(dx,dz)); y=-.42+(top+.42)*(1-d*d*(3-2*d))+.045*hsh(Vector((x*1.1+seed,0,z*1.1)))*(1-d**4)+.02*hsh(Vector((x*4+seed,1,z*4)))
            if front and abs(x)<front: y=max(y,top*.8)
            V.append(bm.verts.new((x,y,z)))
    for j in range(nz):
        for i in range(nx): a=j*(nx+1)+i; bm.faces.new((V[a],V[a+nx+1],V[a+nx+2],V[a+1]))
    mk('mound',bm,'earth',part,bev=0); return lambda x,z:0
def strands(part,n,pt,L,m,w):
    bm=bmesh.new()
    for _ in range(n):
        p,nn=pt(); d=(nn*U(.4,1.2)+Vector((U(-1,1),U(-.2,.8),U(-1,1)))*.7).normalized(); s=d.cross(Vector((U(-1,1),U(-1,1),U(-1,1)))).normalized()*w*U(.7,1.6); l=U(*L); q=p+d*l*.5+nn*l*.12; e=p+d*l; bm.faces.new([bm.verts.new(c) for c in(p-s,p+s,q+s*.8,q-s*.8)]); bm.faces.new([bm.verts.new(c) for c in(q-s*.8,q+s*.8,e+s*.2,e-s*.2)])
    mk('st',bm,m,part,bev=0)
# ---------- блиндаж ----------
D='dug'
for i in range(22): x=-2.42+i*.23; log((x,.60+U(-.012,.012),-1.72+U(-.08,.08)),(x,.60,1.46+U(-.10,.14)),.112+U(-.012,.010),D)
for i in range(13): z=-1.55+i*.235; log((-2.72+U(-.12,.12),.80,z),(2.72+U(-.12,.12),.80,z),.105+U(-.01,.01),D)
mk('film',box(0,.905,-.10,5.1,.012,3.05),'film',D,bev=0); [lump(U(-2.4,2.4),.87,1.42+U(-.02,.06),U(.3,.6),.12,.20,'film',D,3,.03) for _ in range(6)]
mound(D,2.7,-1.6,1.36,1.30,1.35,.82,3)
bm=bmesh.new(); n=34
def mh(x): d=max(0,abs(x)-2.7*.82)/(2.7+1.35-2.7*.82); d=min(1,d); return -.42+1.72*(1-d*d*(3-2*d))+.045*hsh(Vector((x*1.1+3,0,1.36*1.1)))*(1-d**4)+.02*hsh(Vector((x*4+3,1,1.36*4)))
X_=[(i/n*2-1)*4.05 for i in range(n+1)]; B=[bm.verts.new((x,mh(x),1.36)) for x in X_]; A=[bm.verts.new((x,min(mh(x)-.02,.86) if abs(x)<2.62 else -.45,1.36-.03*(abs(x)<2.62))) for x in X_]; [bm.faces.new((A[i],A[i+1],B[i+1],B[i])) for i in range(n)]; mk('face',bm,'earth',D,bev=0)
log((-2.35,.46,1.25),(2.35,.46,1.25),.10,D); log((-2.35,.46,-1.18),(2.35,.46,-1.18),.09,D)                      # прогоны на стойках
for x in(-1.86,-.62,.62,1.86):
    for z in(1.22,-1.16): log((x,-1.32,z),(x,.38,z),.085,D,False)
for q in(-1,1):                                                                                                   # обшивка стен досками
    for i in range(7): mk('pl',box(q*1.965,-1.20+i*.235,0,.03,.215,2.56,Matrix.Rotation(U(-.008,.008),4,'X')),'plank',D,bev=.004)
for i in range(7): mk('pl',box(0,-1.20+i*.235,-1.265,3.92,.215,.03,Matrix.Rotation(U(-.006,.006),4,'Z')),'plank',D,bev=.004)
for i in range(9): mk('fl',box(-1.78+i*.445,-1.27,0,.40,.035,2.5,Matrix.Rotation(U(-.02,.02),4,'Y')),'plank',D,bev=.004)
for z in(-.62,): mk('bunk',box(-1.42,-.72,-.62,1.0,.05,1.2),'plank',D,bev=.006); mk('bunk',box(1.42,-.72,-.62,1.0,.05,1.2),'plank',D,bev=.006); [mk('bl',box(x,-1.0,zz,.07,.55,.07),'plank',D,bev=.004) for x in(-1.0,1.0) for zz in(-.08,-1.15)]
lump(-1.42,-.63,-.62,.84,.16,1.12,'cloth',D,5,.02,k=2); lump(1.42,-.64,-.62,.84,.14,1.12,'cloth',D,5,.02,k=2); lump(-1.44,-.52,-1.03,.46,.16,.28,'bag2',D,4,.02); lump(1.35,-.50,-1.0,.40,.20,.30,'bag2',D,4,.02)
mk('stove',box(.12,-.98,-.98,.30,.46,.36),'steel',D,bev=.01); mk('pipe',cyl((.12,-.78,-1.06),(.12,1.72,-1.06),.045,14),'steel',D,bev=0); mk('cap',lathe([(0,.10),(.09,.03),(.09,.02),(0,.02)],14,Matrix.Translation((.12,1.74,-1.06))),'steel',D,bev=0)
bm=bmesh.new(); R=[[bm.verts.new((-1.80+1.05*i/14+(.05*sin(j*.9)),.40-1.55*j/12,1.33+.035*sin(i*1.9+j*.25)*(j/12+.2)+.02*sin(j*1.3))) for i in range(15)] for j in range(13)]; [bm.faces.new((R[j][i],R[j+1][i],R[j+1][i+1],R[j][i+1])) for j in range(12) for i in range(14)]; o=mk('curt',bm,'cloth',D,bev=0); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.012 # занавеска на полвхода
def bagrow(part,x0,x1,z,y0,rows,ry=0,depth=1):
    for k in range(rows):
        x=x0+(.27 if k%2 else 0)
        while x<x1-.2: w=min(.55,x1-x); lump(x+w/2,y0+.09+k*.165,z+U(-.02,.02),w*1.04,.20,.33,rnd.choice(['bag','bag','bag2']),part,3,.009,U(-.06,.06),U(-.03,.03)); x+=.545
for q in(-1,1):
    for k in range(4):
        for j in range(3 if k<3 else 2): lump(q*(2.28+U(-.03,.03)),.04+k*.165,1.62+.50*j-(.25 if k%2 else 0),.34,.20,.55,rnd.choice(['bag','bag','bag2']),D,3,.009,U(-.06,.06))
def top(): x,z=U(-3.3,3.3),U(-2.4,1.2); d=max(0,abs(x)-2.2)/1.85; e=max(0,-1.1-z)/1.85; d=min(1,math.hypot(d,e)); return Vector((x,-.42+1.72*(1-d*d*(3-2*d))-.01,z)),Vector((0,1.2,0))
strands(D,1500,top,(.08,.26),'grass',.006); strands(D,900,top,(.08,.24),'straw',.005)
for i in range(9): # ветки поверх для маскировки
    x,z=U(-2.3,2.3),U(-1.3,.9); a=U(0,6.3); p=Vector((x,1.34,z)); d=Vector((cos(a),.05,sin(a))); mk('tw',cyl(p-d*.8,p+d*.8,.016,6),'log',D,bev=0); [mk('tw',cyl(p+d*t,p+d*(t+.35)+Vector((U(-.3,.3),U(.05,.25),U(-.3,.3))),.008,5),'log',D,bev=0) for t in(-.5,-.2,.1,.4)]
# ---------- перекрытая щель ----------
L='lid'
for i in range(10): x=-1.03+i*.228; log((x,.58+U(-.012,.012),-1.32+U(-.1,.1)),(x,.58,1.32+U(-.1,.1)),.105+U(-.012,.012),L)
bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=20,y_segments=22,size=1)
for v in bm.verts: x,z=v.co.x,v.co.y; e=max(abs(x),abs(z)); v.co=Vector((x*1.12,.68+.24*(1-e**4)+.035*hsh(Vector((x*2,0,z*2.4)))*(1-e**6),z*1.22))
mk('sod',bm,'earth',L,bev=0)
for q in(-1,1):
    for k in range(3):
        for j in range(4): lump(-.84+j*.55+(.12 if k%2 else 0),.07+k*.165,q*(.98+U(-.02,.02)),.57,.20,.40,rnd.choice(['bag','bag','bag2']),L,3,.009,U(-.06,.06))
strands(L,700,lambda:(Vector((U(-1.0,1.0),.88,U(-1.05,1.05))),Vector((0,1.2,0))),(.08,.24),'grass',.006); strands(L,400,lambda:(Vector((U(-1.0,1.0),.88,U(-1.05,1.05))),Vector((0,1.2,0))),(.08,.2),'straw',.005)
# ---------- мелочи ----------
bagrow('bags',-1.1,1.1,0,-.06,2); bagrow('bags',-.8,.55,0,.27,1); lump(1.35,.06,.18,.55,.19,.33,'bag2','bags',3,.01,.7)
C='crate'
def cr(x,y,z,w,h,l,r=0,op=False): R=Matrix.Rotation(r,4,'Y'); mk('c',box(x,y+h/2,z,w,h,l,R),'green',C,bev=.006); [mk('sl',box(x,y+q*h,z,w+.022,.05,l+.022,R),'green',C,bev=.005) for q in(.18,.82)]; mk('lk',box(x,y+h*.72,z+l/2+.016,.05,.07,.012),'steel',C,bev=.002)
cr(0,-.03,0,.92,.30,.42,.05); cr(.08,.27,-.02,.86,.28,.40,-.12); cr(1.05,-.03,.18,.80,.32,.44,.5); mk('jer',box(-.78,.21,.10,.17,.47,.35,Matrix.Rotation(.4,4,'Y')),'green',C,bev=.03,seg=3); mk('jh',box(-.78,.465,.10,.03,.03,.20,Matrix.Rotation(.4,4,'Y')),'green',C,bev=.008)
for i in range(14): a=U(0,6.3); x,z=U(-1,1.3),U(.35,.9); mk('gz',cyl((x,.02,z),(x+.09*cos(a),.02,z+.09*sin(a)),.012,8),'brass',C,bev=0)
for i in range(5): a=U(0,6.3); x,z=U(-1,1.4),U(.35,1.0); mk('bt',cyl((x,.04,z),(x+.2*cos(a),.04,z+.2*sin(a)),.035,10,.01),'white',C,bev=0)
if __name__=='__main__': finish('line.glb','dug',q=84,ao=24,samples=4,off={'lid':(9,0,0),'bags':(16,0,0),'crate':(22,0,0)},uvk={'dug':1})
