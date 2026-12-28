# Колёсный бронетранспортёр 8x8. Запуск: python btr.py [размер картинки] -> ../assets/btr.glb
# В коде: -z вперёд, y вверх, земля в y=0. Занимает 2,8 x 2,2 x 6,8 м, как укрытие в правилах; десант сидит на крыше на высоте 2,2.
from kit import *
LOW=(.25,1.15); A,B=(.052,.064,.030),(.078,.092,.045)
paint('hull',A,B,3,10,.62,1.0,.6,low=LOW,dusty=.7); paint('hull2',tuple(x*.82 for x in A),tuple(x*.9 for x in B),13,10,.6,1.1,.6,low=LOW,dusty=.6); paint('dark',(.018,.019,.018),(.032,.033,.030),23,10,.55,1.2,.9,low=LOW)
paint('hub',tuple(x*.8 for x in A),B,33,6,.62,.9,.8,low=(.1,1.6),dusty=.9); plain('tyre',(.014,.0135,.013),(.026,.025,.023),.9,43,10,scale=40,bump=.5,dirt=(.17,.13,.08),dirty=1.0); plain('glass',(.006,.009,.010),(.010,.014,.015),.12,53,10,dirty=.3); plain('lamp',(.45,.45,.42),(.62,.62,.58),.15,63,10,dirty=.3)
plain('yellow',(.55,.38,.02),(.65,.46,.04),.6,73,10,dirty=.7); plain('canvas',(.075,.075,.045),(.12,.115,.072),.95,83,10,scale=60,bump=1.2); plain('wood',(.16,.095,.045),(.27,.17,.085),.8,93,10,scale=20,st=(1,.08,1),bump=.8); plain('rope',(.20,.15,.09),(.30,.23,.14),.95,94,10,scale=200,bump=1)
# ---------- корпус: сечения вдоль z. (z, низ, полуширина низа, перелом y, полуширина перелома, верх, полуширина верха)
def sec(z,b,wb,k1,w1,k2,w2,t,wt): P=[(wb,b),(w1,k1),(w2,k2),(wt,t)]; return [Vector((x,y,z)) for x,y in P]+[Vector((-x,y,z)) for x,y in P[::-1]]
S=[(-3.40,1.00,.62,1.08,.82,1.16,.84,1.20,.66),(-3.05,.72,.78,1.00,1.02,1.24,1.06,1.46,.80),(-2.62,.58,.80,.96,1.17,1.30,1.20,1.73,.86),(-2.20,.55,.80,.95,1.22,1.32,1.25,2.06,.88),(-2.02,.55,.80,.95,1.22,1.32,1.25,2.165,.90),(-1.0,.55,.80,.95,1.22,1.32,1.25,2.175,.93),(1.0,.55,.80,.95,1.22,1.32,1.25,2.175,.93),(2.55,.56,.80,.95,1.22,1.32,1.25,2.16,.92),(3.05,.68,.80,1.00,1.17,1.32,1.20,2.02,.90),(3.36,.90,.76,1.05,1.10,1.32,1.13,1.72,.90)]
hull=mk('hull',loft([sec(*s) for s in S]),'hull',bev=.022,smooth=12,seg=3)
WZ=(-2.42,-1.06,.72,2.08); R0=.555
for z in WZ:
    for q in(-1,1): cut(hull,cyl((q*.78,.60,z),(q*1.5,.60,z),.655,40))
    cut(hull,box(0,.45,z,2.7,.30,1.20))
for z in WZ:
    for q in(-1,1):
        mk('lip',arch(q*1.19,q*1.262,.60,z,.650,.692,.22),'hull2',bev=.008)
        # колесо
        T=axis((q*.86,R0,z),(q,0,0)); P=[(.30,.015),(.40,0),(.50,.012),(.545,.05),(.555,.09),(.555,.24),(.545,.28),(.50,.318),(.40,.330),(.33,.318),(.305,.30)]; mk('tyre',lathe(P,56,T),'tyre',bev=0)
        for i in range(30):
            a=i*2*pi/30
            for s_,o in((-1,0),(1,.5)): b=a+o*2*pi/30; mk('lug',box(q*(.86+.165+s_*.075),R0+.560*sin(b),z+.560*cos(b),.150,.060,.034,Matrix.Rotation(pi/2-b,4,'X')@Matrix.Rotation(s_*q*.55,4,'Z') if 0 else Matrix.Rotation(-b,4,'X')@Matrix.Rotation(pi/2,4,'X')),'tyre',bev=0)
        mk('rim',lathe([(.31,.06),(.31,.30),(.285,.31),(.27,.285),(.255,.23),(.16,.215),(.15,.25),(.13,.275),(.06,.285),(0,.285)],40,T),'hub',bev=.004,smooth=30)
        for i in range(8): a=i*pi/4+.2; mk('nut',cyl((q*(.86+.215),R0+.205*sin(a),z+.205*cos(a)),(q*(.86+.245),R0+.205*sin(a),z+.205*cos(a)),.017,6),'hub',bev=0)
        for i in range(6): a=i*pi/3; mk('hb',cyl((q*(.86+.27),R0+.095*sin(a),z+.095*cos(a)),(q*(.86+.288),R0+.095*sin(a),z+.095*cos(a)),.011,6),'hub',bev=0)
        mk('axle',cyl((q*.45,R0,z),(q*.95,R0,z),.075,16),'dark',bev=0); mk('arm',prism([(z-.05,.62),(z+.05,.62),(z+.30,.72),(z+.30,.80),(z-.05,.70)],q*.70,q*.78),'dark',bev=.01)
mk('belly',box(0,.62,0,1.45,.30,5.6),'dark',bev=.03)
# ---------- сварные швы, люки, петли, поручни ----------
def side(z,y,q,out=0): # точка на верхнем наклонном борту и его нормаль
    t=(y-1.32)/(2.175-1.32); x=1.25+(.93-1.25)*t; n=Vector((q*(2.175-1.32),.32,0)).normalized(); return Vector((q*x,y,z))+n*out,n
def plate_side(z0,z1,y0,y1,th,m,bev=.008):
    for q in(-1,1): panel(q,z0,z1,y0,y1,th,m,bev)
def panel(q,z0,z1,y0,y1,th,m,bev=.008,r=0):
    bm=bmesh.new(); V=[]
    for o_ in(-.02,th): V.append([bm.verts.new(side(z,y,q,o_)[0]) for z,y in((z0,y0),(z1,y0),(z1,y1),(z0,y1))])
    bm.faces.new(V[0]); bm.faces.new(V[1]); [bm.faces.new((V[0][i],V[0][(i+1)%4],V[1][(i+1)%4],V[1][i])) for i in range(4)]; return mk('panel',bm,m,bev=bev,smooth=30)
for q in(-1,1):
    panel(q,-.42,.16,1.36,2.10,.022,'hull2',.014); panel(q,-.36,.10,1.42,2.04,.034,'hull',.012)                 # боковая дверь
    for y in(1.55,1.92): p,n=side(-.42,y,q,.03); mk('hin',cyl(p-Vector((0,.06,0)),p+Vector((0,.06,0)),.022,12),'dark',bev=0)
    p,n=side(.06,1.75,q,.05); mk('hdl',cyl(p-Vector((0,0,.07)),p+Vector((0,0,.07)),.012,10),'dark',bev=0)
    for z in(-1.55,-.95,.62,1.18,1.75):                                                                          # бойницы и смотровые щели
        p,n=side(z,1.80,q,.0); mk('port',lathe([(0,-.02),(.085,-.02),(.085,.022),(.072,.030),(.045,.030),(.040,.045),(0,.047)],24,axis(p,n)),'hull2',bev=.003); p,n=side(z+.24,1.88,q,.02); mk('vis',box(p.x,p.y,p.z,.05,.055,.17,Matrix.Rotation(q*.36,4,'Z')),'hull2',bev=.008); p,n=side(z+.24,1.88,q,.047); mk('visg',box(p.x,p.y,p.z,.006,.032,.13,Matrix.Rotation(q*.36,4,'Z')),'glass',bev=0)
    for z0,z1 in((-1.75,-.62),(.42,1.95)):                                                                       # поручни
        a,_=side(z0,2.10,q,.075); b,_=side(z1,2.10,q,.075); mk('rail',cyl(a,b,.013,10),'dark',bev=0); [mk('rs',cyl(side(z,2.10,q,-.01)[0],side(z,2.10,q,.075)[0],.011,8),'dark',bev=0) for z in(z0,(z0+z1)/2,z1)]
    for z in(-1.74,1.40): p,n=side(z,1.40,q,0); mk('step',box(q*1.285,1.335,z,.10,.025,.30),'dark',bev=.006)
    # глушители сзади
    mk('ex',cyl((q*1.05,1.62,2.05),(q*1.05,1.62,2.95),.105,24,.02),'dark',bev=0); mk('exs',prism([(2.0,1.50),(3.0,1.50),(3.0,1.545),(2.0,1.545)],q*.95,q*1.19),'hull2',bev=.006); mk('ext',cyl((q*1.05,1.62,2.95),(q*1.10,1.66,3.14),.045,16),'dark',bev=0)
    for i in range(7): mk('exh',box(q*1.155,1.64,2.14+i*.12,.010,.15,.05),'hull2',bev=.003)
    # фары с решёткой
    p=Vector((q*.80,1.44,-3.05)); mk('lb',lathe([(0,.06),(.07,.05),(.098,0),(.098,-.05),(.085,-.055),(.085,-.03),(0,-.03)],24,axis(p,(0,0,1))),'dark',bev=0); mk('lg',lathe([(0,.0),(.084,.0),(.06,.018),(0,.026)],24,axis(p-Vector((0,0,.034)),(0,0,-1))),'lamp',bev=0)
    for i in range(3): mk('gr',cyl((q*.80-.06+i*.06,1.34,-3.13),(q*.80-.06+i*.06,1.54,-3.13),.007,8),'dark',bev=0)
    for y in(1.34,1.54): mk('gr',cyl((q*.80-.11,y,-3.12),(q*.80+.11,y,-3.12),.009,8),'dark',bev=0); mk('gr',cyl((q*.80-.11,y,-3.12),(q*.80-.11,y,-2.98),.009,8),'dark',bev=0); mk('gr',cyl((q*.80+.11,y,-3.12),(q*.80+.11,y,-2.98),.009,8),'dark',bev=0)
    mk('hook',sweep([(-3.36,1.02,.05,.05),(-3.46,1.00,.05,.045),(-3.47,.92,.05,.04),(-3.40,.90,.05,.03)],.05,.04,5),'dark',bev=0); PARTS[-1][0].data.transform(Matrix.Translation((q*.55,0,0)))
    mk('rlamp',box(q*.98,1.52,3.32,.13,.08,.05),'dark',bev=.008); mk('rl',box(q*.98,1.52,3.347,.10,.05,.01),'lamp' if q>0 else 'yellow',bev=.003)
def tilt(z0,y0,z1,y1): return Matrix.Rotation(math.atan2(y1-y0,z1-z0),4,'X')
fy=lambda z: np.interp(z,[s[0] for s in S],[s[7] for s in S])
for q in(-1,1):                                                                                                  # лобовые окна с откинутыми крышками
    zc=-2.40; T=tilt(-2.62,fy(-2.62),-2.20,fy(-2.20)); n=T.inverted()@Vector((0,1,0)); c=Vector((q*.43,(fy(-2.62)+fy(-2.20))/2,-2.41)); f=lambda u,m,w,l,h,bv=.008: mk('win',box(*(c+n*u),w,h,l,T.inverted() if 0 else Matrix.Rotation(-math.atan2(fy(-2.20)-fy(-2.62),.42),4,'X')),m,bev=bv)
    f(.012,'hull2',.66,.46,.05); f(.036,'glass',.54,.34,.02,.004); f(.03,'dark',.02,.36,.045)
    mk('cov',box(q*.43,2.235,-1.93,.62,.025,.36,Matrix.Rotation(.22,4,'X')),'hull2',bev=.008); [mk('ch',cyl((q*.43-.2+i*.4,2.19,-2.10),(q*.43-.1+i*.4,2.19,-2.10),.02,12),'dark',bev=0) for i in(0,1)]
mk('wave',box(0,1.42,-2.96,1.45,.02,.44,Matrix.Rotation(-.62,4,'X')),'hull2',bev=.008); mk('yel',box(0,1.12,-3.415,.95,.11,.012,Matrix.Rotation(.12,4,'X')),'yellow',bev=.002)
# крыша: люки по краям, чтобы десанту было где сидеть
def hatch(x,z,w,l,y=2.178): mk('ht',box(x,y,z,w+.07,.03,l+.07),'hull2',bev=.010); mk('ht',box(x,y+.016,z,w,.03,l),'hull',bev=.012,seg=3); [mk('hh',cyl((x-w*.36+i*w*.72-.04,y+.03,z-l/2-.02),(x-w*.36+i*w*.72+.04,y+.03,z-l/2-.02),.018,12),'dark',bev=0) for i in(0,1)]; mk('hb',sweep([(z+l*.18,y+.03),(z+l*.20,y+.062),(z+l*.34,y+.062),(z+l*.36,y+.03)],.016,.014,4),'dark',bev=0); PARTS[-1][0].data.transform(Matrix.Translation((x,0,0)))
hatch(-.46,-.62+.75,.56,.62); hatch(.46,.13,.56,.62); hatch(-.45,1.62,.60,.70); hatch(.45,1.62,.60,.70); hatch(0,-1.62+.0,.44,.40) if 0 else None
for i in range(9): mk('grille',box(0,2.186,2.10+i*.052,1.10,.018,.022,Matrix.Rotation(.5,4,'X')),'dark',bev=0)
mk('gf',box(0,2.176,2.31,1.22,.020,.56),'hull2',bev=.006)
for x,z in((.70,-1.62),(-.70,-1.62),(.30,-1.78),(-.30,-1.78)): mk('per',box(x,2.215,z,.17,.09,.09),'hull2',bev=.012); mk('perg',box(x,2.225,z-.046,.13,.045,.008),'glass',bev=0)
# ---------- башня: спереди, чтобы не мешать сидящим ----------
tz=-1.18; mk('ring',lathe([(.66,0),(.66,.02),(.64,.035),(.60,.04)],48,Matrix.Translation((0,2.165,tz))),'hull2',bev=0)
mk('tur',lathe([(0,-.02),(.60,-.02),(.60,.02),(.585,.05),(.44,.245),(.40,.265),(0,.275)],20,Matrix.Translation((0,2.19,tz))),'hull',bev=.012,smooth=14,seg=3)
mk('mant',box(0,2.315,tz-.50,.36,.17,.26,Matrix.Rotation(-.12,4,'X')),'hull2',bev=.03,seg=3)
mk('gun',lathe([(.055,0),(.055,.30),(.042,.32),(.032,.34),(.030,.95),(.024,1.0),(.022,1.46),(.034,1.48),(.036,1.60),(.030,1.62),(.012,1.62),(.012,1.50),(0,1.50)],24,axis((0,2.325,tz-.55),(0,.01,-1))),'dark',bev=0); mk('coax',lathe([(.026,0),(.026,.16),(.017,.17),(.015,.52),(.020,.54),(.020,.60),(.006,.60),(0,.55)],16,axis((.125,2.315,tz-.58),(0,.01,-1))),'dark',bev=0)
mk('sight',box(-.27,2.44,tz-.12,.17,.13,.20),'hull2',bev=.014); mk('sg',box(-.27,2.45,tz-.223,.12,.075,.008),'glass',bev=0); mk('tl',lathe([(0,.06),(.06,.05),(.08,0),(.08,-.03),(0,-.02)],20,axis((.30,2.43,tz-.24),(0,0,1))),'dark',bev=0); mk('tlg',cyl((.30,2.43,tz-.275),(.30,2.43,tz-.268),.070,20),'lamp',bev=0)
for q in(-1,1):
    for i in range(3): a=q*(1.95+i*.26); d=Vector((sin(a),.75,-cos(a)*-1 if 0 else cos(a)*-1)).normalized(); c=Vector((sin(a)*.53,2.27,tz-cos(a)*.53)); mk('smoke',cyl(c,c+d*.20,.042,16,.004),'dark',bev=0)
# ---------- снаряжение ----------
mk('box',box(-.98,1.55,-1.90,.16,.22,.50,Matrix.Rotation(-.25,4,'Z')),'hull2',bev=.012); mk('box',box(.98,1.55,-1.90,.16,.22,.50,Matrix.Rotation(.25,4,'Z')),'hull2',bev=.012)
def roll(a,b,r,m='canvas',seed=0):
    L=(Vector(b)-Vector(a)).length; n=14; P=[(0,0)]+[(r*(1+.10*sin(i*2.1+seed)*(1 if 0<i<n else 0)-(.12 if i in(4,10) else 0))*(1 if 0<i<n else .82),L*i/n) for i in range(n+1)]+[(0,L)]; mk('roll',lathe(P,20,axis(a,Vector(b)-Vector(a)),lambda i:1+.03*sin(i*3+seed)),m,bev=0)
roll((-.62,2.26,2.82),(.62,2.26,2.82),.10); [mk('st',lathe([(.106,0),(.110,.004),(.110,.036),(.106,.04)],20,axis((x,2.26,2.82),(1,0,0))),'dark',bev=0) for x in(-.36,.32)]
p,n=side(1.0,1.62,-1,.05); mk('shov',cyl((p.x,p.y,.55),(p.x,p.y,1.62),.017,10),'wood',bev=0); mk('shovb',box(p.x,p.y,1.74,.012,.17,.26,Matrix.Rotation(-.36,4,'Z')),'dark',bev=.004)
C=[]                                                          # трос на правом борту
for i in range(60):
    t=i/59; z=.45+1.5*t; y=1.56+.07*sin(t*pi*2)-.10*sin(t*pi); C.append(side(z,y,1,.035)[0])
RR=[]
for i,c in enumerate(C): t=(C[min(i+1,59)]-C[max(i-1,0)]).normalized(); u=t.orthogonal().normalized(); w=t.cross(u); RR.append([c+(u*cos(k*pi/4+i*.7)+w*sin(k*pi/4+i*.7))*.014*(1+.12*(k%2)) for k in range(8)])
mk('cable',loft(RR),'dark',bev=0)
mk('ant',cyl((-.72,2.16,1.05),(-.72,2.30,1.05),.028,12),'dark',bev=0)
mk('plateb',box(0,1.34,3.375,.52,.12,.01),'hull2',bev=.002); mk('rd',box(0,1.86,3.23,1.0,.42,.03,Matrix.Rotation(-.55,4,'X')),'hull2',bev=.010)
if __name__=='__main__': finish('btr.glb','btr',q=82,ao=24,samples=4)
