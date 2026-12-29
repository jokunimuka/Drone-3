# Санитарная «буханка». Запуск: python van.py [размер картинки] -> ../assets/van.glb. Части: van, van_glass, van_wheel.
# В коде: -z вперёд (в игре развёрнута), земля в y=0. Внутри пол на высоте .55, лавки и кресла: пехота сидит в кузове.
from kit import *
A,B=(.115,.150,.062),(.150,.190,.085); LOW=(.35,.95)
paint('body_',A,B,4,9,.42,.75,.8,low=LOW,dusty=.5); paint('dark',(.016,.016,.016),(.028,.027,.025),14,8,.6,1,.9,low=(.2,.9)); paint('inner',(.17,.19,.14),(.22,.24,.18),24,8,.6,1.0,.8,dusty=.35); paint('hub',(.32,.33,.28),(.42,.43,.37),34,6,.5,.9,.9,low=(.1,1.3),dusty=.8)
plain('tyre',(.014,.0135,.013),(.026,.025,.023),.9,44,8,scale=40,bump=.5,dirt=(.17,.13,.08),dirty=1.0); plain('lamp',(.50,.50,.47),(.65,.65,.6),.12,54,8,dirty=.2); plain('orange',(.60,.17,.01),(.70,.24,.02),.3,64,8); plain('redl',(.35,.010,.008),(.45,.016,.012),.3,65,8); plain('white',(.62,.62,.58),(.74,.74,.70),.5,74,8,dirty=.6,dirt=(.20,.16,.10)); plain('green',(.012,.13,.035),(.018,.17,.048),.5,75,8,dirty=.6,dirt=(.16,.13,.08))
plain('seat',(.045,.030,.018),(.075,.050,.030),.6,84,8,scale=40,bump=.8); plain('rub',(.012,.012,.012),(.02,.02,.019),.75,85,8); plain('glassm',(.02,.03,.03),(.03,.04,.04),.05,86,8,dirty=.1)
# кузов: сечения вдоль z, скруглённый прямоугольник
def sect(z,y0,y1,w,e,tw=1.0,n=64):
    R=[]
    for i in range(n):
        t=(i+.5)*2*pi/n; c,s=cos(t),sin(t); x=w*math.copysign(abs(c)**(2/e),c); y=(y0+y1)/2+(y1-y0)/2*math.copysign(abs(s)**(2/e),s); x*=1-(1-tw)*max(0,(y-1.35)/.85); R.append(Vector((x,y,z)))
    return R
Z=[(-2.14,.62,1.60,.74,5,.93),(-2.10,.56,1.72,.83,5.5,.93),(-2.02,.52,1.86,.90,6,.93),(-1.90,.50,1.985,.945,6.5,.93),(-1.72,.50,2.11,.965,7,.935),(-1.50,.50,2.19,.970,7.5,.94),(-1.1,.50,2.225,.972,8,.94),(0,.50,2.240,.972,8,.94),(1.2,.50,2.230,.972,8,.94),(1.80,.50,2.200,.970,7.5,.94),(1.98,.50,2.155,.958,7,.94),(2.06,.52,2.10,.935,6.5,.94),(2.10,.55,2.04,.90,6,.94)]
body=mk('shell',loft([sect(*z) for z in Z]),'body_',bev=0,smooth=50); m=body.modifiers.new('s','SOLIDIFY'); m.thickness=.035; m.offset=-1; m.use_even_offset=True
bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(body.evaluated_get(bpy.context.evaluated_depsgraph_get())); body.modifiers.clear(); body.data=me   # сначала пустотелый кузов, потом окна
WIN=[]
def rrect(z0,z1,y0,y1,r=.07,n=5): # контур окна в плоскости борта (z,y)
    P=[]
    for cz,cy,a0 in((z1-r,y1-r,0),(z0+r,y1-r,pi/2),(z0+r,y0+r,pi),(z1-r,y0+r,3*pi/2)): P+=[(cz+r*cos(a0+i*pi/2/n),cy+r*sin(a0+i*pi/2/n)) for i in range(n+1)]
    return P
SW=[(-1.62,-.98,1.34,1.90),(-.42,.42,1.36,1.88),(.72,1.62,1.36,1.88)]
def wall_x(y): return .972*(1-.06*max(0,(y-1.35)/.85))
for z0,z1,y0,y1 in SW:
    cut(body,prism(rrect(z0,z1,y0,y1),-1.3,1.3))
    for q in(-1,1):
        P=rrect(z0,z1,y0,y1); I=rrect(z0+.02,z1-.02,y0+.02,y1-.02,.055); bm=bmesh.new(); O_=[bm.verts.new((q*(wall_x(y)+.010),y,z)) for z,y in rrect(z0-.018,z1+.018,y0-.018,y1+.018,.085)]; N_=[bm.verts.new((q*(wall_x(y)+.010),y,z)) for z,y in I]; O2=[bm.verts.new((q*(wall_x(y)-.04),y,z)) for z,y in rrect(z0-.018,z1+.018,y0-.018,y1+.018,.085)]; N2=[bm.verts.new((q*(wall_x(y)-.04),y,z)) for z,y in I]; n=len(I)
        for i in range(n): j=(i+1)%n; bm.faces.new((O_[i],O_[j],N_[j],N_[i])); bm.faces.new((O2[i],N2[i],N2[j],O2[j])); bm.faces.new((N_[i],N_[j],N2[j],N2[i])); bm.faces.new((O_[i],O2[i],O2[j],O_[j]))
        mk('gum',bm,'rub',bev=0); bm=bmesh.new(); bm.faces.new([bm.verts.new((q*(wall_x(y)-.012),y,z)) for z,y in P]); mk('gl',bm,'glassm','van_glass',bev=0)
# лобовое (две половины) и задние окна
def front(q,x0,x1,y0,y1,z,back=False):
    zz=lambda x,y: z
    P=rrect(x0,x1,y0,y1,.08); bm=bmesh.new(); a=[bm.verts.new((q*x,y,z-.45)) for x,y in P]; b=[bm.verts.new((q*x,y,z+.45)) for x,y in P]; n=len(P); bm.faces.new(a); bm.faces.new(b); [bm.faces.new((a[i],a[(i+1)%n],b[(i+1)%n],b[i])) for i in range(n)]; cut(body,bm)
def zf(y,x): # поверхность носа: где стенка при этой высоте
    lo=None
    for a,b in zip(Z,Z[1:]):
        for k in range(80):
            t=k/80; s=[a[i]+(b[i]-a[i])*t for i in range(6)]; w=s[3]*(1-(1-s[5])*max(0,(y-1.35)/.85)); u=((abs(x)/w)**s[4]+(abs(y-(s[1]+s[2])/2)/((s[2]-s[1])/2))**s[4])
            if u<=1: return s[0]
    return -1.5
def zb(y,x):
    for a,b in zip(Z[::-1],Z[::-1][1:]):
        for k in range(80):
            t=k/80; s=[a[i]+(b[i]-a[i])*t for i in range(6)]; w=s[3]*(1-(1-s[5])*max(0,(y-1.35)/.85))
            if (abs(x)/w)**s[4]+(abs(y-(s[1]+s[2])/2)/((s[2]-s[1])/2))**s[4]<=1: return s[0]
    return 1.6
for q in(-1,1):
    for x0,x1,y0,y1,fn,sg in((.035,.67,1.31,1.80,zf,-1),(.10,.66,1.40,1.88,zb,1)):
        front(q,x0,x1,y0,y1,-2.05 if sg<0 else 2.05); O_,I=rrect(x0-.018,x1+.018,y0-.018,y1+.018,.09),rrect(x0+.02,x1-.02,y0+.02,y1-.02,.065); n=len(I); bm=bmesh.new(); o1=[bm.verts.new((q*x,y,fn(y,x)+sg*.012)) for x,y in O_]; i1=[bm.verts.new((q*x,y,fn(y,x)+sg*.012)) for x,y in I]; o2=[bm.verts.new((q*x,y,fn(y,x)-sg*.035)) for x,y in O_]; i2=[bm.verts.new((q*x,y,fn(y,x)-sg*.035)) for x,y in I]
        for i in range(n): j=(i+1)%n; bm.faces.new((o1[i],o1[j],i1[j],i1[i])); bm.faces.new((o2[i],i2[i],i2[j],o2[j])); bm.faces.new((i1[i],i1[j],i2[j],i2[i])); bm.faces.new((o1[i],o2[i],o2[j],o1[j]))
        mk('gum',bm,'rub',bev=0); bm=bmesh.new(); bm.faces.new([bm.verts.new((q*x,y,fn(y,x)-sg*.010)) for x,y in rrect(x0,x1,y0,y1,.08)]); bmesh.ops.triangulate(bm,faces=bm.faces[:]); mk('gl',bm,'glassm','van_glass',bev=0)
    if 1: mk('wiper',cyl((q*.30,1.31,zf(1.31,.3)-.035),(q*.42,1.58,zf(1.58,.42)-.03),.006,8),'dark',bev=0)
# колёсные арки и колёса
WZ=(-1.32,1.02); R0=.385
for z in WZ:
    cut(body,cyl((-1.3,.46,z),(1.3,.46,z),.475,40))
    for q in(-1,1):
        mk('arch',arch(q*.94,q*.988,.46,z,.470,.500,-.05),'body_',bev=.006)
    mk('axle',cyl((-.75,R0,z),(.75,R0,z),.045,12),'dark',bev=0); mk('dif',lathe([(0,-.12),(.08,-.10),(.12,0),(.08,.10),(0,.12)],16,axis((.10,R0,z),(0,0,1))),'dark',bev=0)
    for q in(-1,1): mk('inw',arch(q*.60,q*.955,.46,z,.478,.492,-.05),'dark',bev=0); mk('inw',cyl((q*.585,.46,z),(q*.60,.46,z),.49,36),'dark',bev=0)
for q in(-1,1): mk('frame',box(q*.42,.46,0,.07,.12,3.7),'dark',bev=.008); mk('spr',box(q*.55,.40,-1.32,.06,.035,1.0),'dark',bev=.005); mk('spr',box(q*.55,.40,1.02,.06,.035,1.0),'dark',bev=.005)
# колесо отдельной частью: ось в начале координат, наружу смотрит +x. В игре их четыре, они крутятся и ходят вверх-вниз
W='van_wheel'; X=0; zc,q=0,1; T=axis((X-.1125,0,0),(1,0,0))
mk('tyre',lathe([(.20,.02),(.26,0),(.34,.012),(.375,.04),(.385,.07),(.385,.155),(.375,.185),(.34,.213),(.26,.225),(.22,.21),(.20,.19)],44,T,None),'tyre',W,bev=0)
for i in range(36):
    a=i*2*pi/36; [mk('lug',box(X+s_*.045,.386*sin(b),.386*cos(b),.085,.030,.022,Matrix.Rotation(-b,4,'X')@Matrix.Rotation(pi/2,4,'X')),'tyre',W,bev=0) for s_,b in((-1,a),(1,a+pi/36))]
mk('rim',lathe([(.205,.03),(.205,.200),(.192,.205),(.180,.185),(.165,.150),(.10,.140),(.095,.165),(.070,.175),(.066,.215),(.050,.225),(0,.225)],36,T),'hub',W,bev=0); [mk('nut',cyl((X+.0295,.125*sin(a),.125*cos(a)),(X+.0435,.125*sin(a),.125*cos(a)),.011,6),'hub',W,bev=0) for a in [i*2*pi/5 for i in range(5)]]
mk('drum',lathe([(0,.02),(.17,.02),(.19,.05),(.19,.14)],28,T),'dark',W,bev=0)
# бамперы, фары, решётка, двери
for z,s_ in((-2.24,-1),(2.17,1)): mk('bump',box(0,.60,z,1.62,.12,.055),'dark',bev=.016,seg=3)
for q in(-1,1):
    zl=zf(1.02,.56); mk('hl',lathe([(.105,-.03),(.118,.012),(.112,.030),(.098,.030),(.098,.018),(0,.030)],32,axis((q*.56,1.02,zl),(0,0,-1))),'body_',bev=0); mk('hlg',lathe([(.097,.018),(.06,.034),(0,.040)],28,axis((q*.56,1.02,zl),(0,0,-1))),'lamp',bev=0); mk('ind',lathe([(.040,0),(.038,.020),(0,.030)],18,axis((q*.70,.84,zf(.84,.70)+.004),(0,0,-1))),'orange',bev=0)
    mk('mir',cyl((q*.95,1.62,-1.66),(q*1.10,1.66,-1.74),.008,8),'dark',bev=0); mk('mirb',box(q*1.13,1.62,-1.75,.13,.21,.025),'dark',bev=.012,seg=3)
    mk('rl',box(q*.80,.92,2.115,.09,.16,.03),'redl',bev=.010); mk('hin',cyl((q*.915,1.10,2.05),(q*.915,1.18,2.05),.014,10),'dark',bev=0)
    for z in(-1.72,-.93,-.50,.50): # щели дверей
        if q>0 or z<-.6: mk('gap',box(q*.9755,1.03,z,.004,.92,.007),'rub',bev=0)
    if q>0 or 1: mk('gap',box(q*.9755,1.22,-1.325,.004,.006,.80),'rub',bev=0); mk('hdl',box(q*.990,1.16,-1.02,.022,.022,.11),'dark',bev=.006)
    mk('gutter',box(q*.945,2.02,.05,.02,.014,3.4),'body_',bev=.004); mk('band',box(q*.977,1.235,.35,.010,.022,2.6),'body_',bev=.004)
mk('gapr',box(0,1.25,2.108,.007,1.15,.004),'rub',bev=0); mk('hdr',box(.06,1.22,2.125,.10,.020,.025),'dark',bev=.006); mk('num',box(0,.80,2.115,.40,.10,.008),'white',bev=.002); mk('num',box(0,.80,zf(.80,0)-.012,.40,.10,.008),'white',bev=.002)
for i in range(6): y=.98+i*.035; mk('grl',box(0,y,zf(y,.2)-.004,.46,.012,.014),'dark',bev=.003)
for z in(-.9,.2,1.3): mk('rib',box(0,2.238,z,1.5,.014,.05),'body_',bev=.006)
mk('vent',box(0,2.245,.75,.42,.05,.36),'body_',bev=.018,seg=3); mk('flash',lathe([(.07,0),(.07,.02),(.055,.09),(.03,.105),(0,.108)],24,Matrix.Translation((0,2.17,-1.42))),'orange',bev=0)
# белый крест на зелёном: с боков, сзади
def mark(p,u,v,n):
    p,u,v,n=map(Vector,(p,u,v,n))
    for a,b,d,m in((.27,.27,.004,'green'),(.205,.070,.008,'white'),(.070,.205,.0084,'white')):
        bm=bmesh.new(); bm.faces.new([bm.verts.new(p+n*d+u*i*a+v*j*b) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]); r=bmesh.ops.extrude_face_region(bm,geom=bm.faces[:]); bmesh.ops.translate(bm,vec=-n*.006,verts=[x for x in r['geom'] if isinstance(x,bmesh.types.BMVert)]); mk('mark',bm,m,bev=0)
for q in(-1,1): mark((q*.974,1.02,.40),(0,0,1),(0,1,0),(q,0,0))
mark((-.45,1.06,2.103),(1,0,0),(0,1,0),(0,0,1))
# салон
fl=mk('floor',box(0,.545,.05,1.84,.03,3.9),'inner',bev=0); [cut(fl,cyl((q*.60,.46,z),(q*1.2,.46,z),.480,40)) for z in WZ for q in(-1,1)]
for i in range(16): mk('fr',box(0,.562,-.75+i*.17,1.75,.006,.02),'inner',bev=0)
for q in(-1,1): mk('bench',box(q*.74,.92,.72,.36,.08,2.0),'seat',bev=.025,seg=3); mk('bback',box(q*.915,1.17,.72,.05,.26,2.0),'seat',bev=.02,seg=3); [mk('bl',cyl((q*.60,.55,z),(q*.60,.89,z),.014,8),'dark',bev=0) for z in(-.2,.7,1.6)]
for q in(-1,1): mk('fs',box(q*.46,.93,-1.05,.46,.12,.46),'seat',bev=.04,seg=3); mk('fb',box(q*.46,1.22,-.80,.44,.52,.09,Matrix.Rotation(.12,4,'X')),'seat',bev=.035,seg=3)
mk('eng',box(0,.86,-1.45,.42,.60,.80),'inner',bev=.05,seg=3); mk('dash',box(0,1.20,-1.86,1.66,.12,.20),'dark',bev=.03,seg=3); T=axis((-.46,1.24,-1.60),(0,.80,.55)); mk('wheel',lathe([(.200,-.010),(.212,0),(.200,.010),(.188,0),(.200,-.010)],36,T),'rub',bev=0); mk('wst',cyl((-.46,1.24,-1.60),(-.46,.95,-1.80),.02,10),'dark',bev=0); [mk('spk',cyl((-.46,1.235,-1.60),T@Vector((.2*cos(a),0,.2*sin(a))),.009,8),'dark',bev=0) for a in(.5,2.6,4.7)]
for z in(-.55,.6,1.75): mk('hoop',sweep([(z-.015,.6),(z-.015,2.1)],1.80,.02,1),'inner',bev=0) if 0 else None
mk('bag',box(-.30,.70,1.70,.34,.26,.26),'green',bev=.05,seg=3); mark((-.30,.72,1.569),(-.35,0,0),(0,.35,0),(0,0,-1))
if __name__=='__main__': finish('van.glb','van',q=82,ao=24,samples=4,off={'van_wheel':(5,.385,0)})
