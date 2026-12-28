# Деревья посадки: восемь пород и силуэтов, кусты, дальние деревья. Запуск: python trees.py -> ../assets/trees.glb и ../assets/pine.webp
# Правила игры знают у дерева три коробки: ствол, нижняя крона, верхняя крона. Поэтому каждая порода состоит из трёх кусков: wood, low, top.
# low заполняет коробку 4 x 2.5 x 4, top 2.5 x 2.2 x 2.5 и растёт выше неё (рост у пород разный). wood: высота 1 = ствол до листвы, толщина в метрах.
# Картинки листьев: leaf.webp (клетки 0 ясень, 1 дуб, 2 осина, 3 осина осенью), pine.webp (хвоя). Цвет вершины = сколько туда доходит света.
import bpy, math, os, sys
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True); UP=np.array([0,1.,0])
def nrm(v): return v/max(1e-9,np.linalg.norm(v))
MATS={n:bpy.data.materials.new(n) for n in('leaf','pine','bark','birch')}
def mesh(name,P,N,U,C,F,mat):
    me=bpy.data.meshes.new(name); P=np.array(P); N=np.array(N); w=lambda a:np.stack([a[:,0],-a[:,2],a[:,1]],1); me.from_pydata(w(P).tolist(),[],F); me.materials.append(MATS[mat]); idx=np.array([l.vertex_index for l in me.loops])
    uv=me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv',np.array(U,'f4')[idx].ravel()); c=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); c.data.foreach_set('color',np.concatenate([np.repeat(np.array(C,'f4')[:,None],3,1),np.ones((len(C),1),'f4')],1).ravel())
    me.shade_smooth(); me.normals_split_custom_set_from_vertices(w(N/np.linalg.norm(N,axis=1,keepdims=True)).tolist()); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return len(F)
# ---------- листва: пучки веток (кочки) заполняют форму, на поверхности каждой карточки с листьями ----------
def leaves(name,blobs,n,size,cell,seed,droop=0,W=None,clip=None,mat='leaf',H=None):
    R=np.random.default_rng(seed); P,N,U,C,F=[],[],[],[],[]; B=np.array([b[0] for b in blobs]); S=np.array([b[1] for b in blobs]); vol=S[:,0]*S[:,2]+S[:,0]*S[:,1]; cnt=np.maximum(3,np.round(n*vol/vol.sum())).astype(int); lo,hi=(B-S).min(0),(B+S).max(0); mid,half=(lo+hi)/2,(hi-lo)/2; ux,uy=(cell%2)*.5,(.5 if cell<2 else 0)
    for b,s,m in zip(B,S,cnt):
        for i in range(m):
            t=i*2.39996+R.random()*.6; y=1-2*(i+.5)/m; r=math.sqrt(1-y*y); q=np.array([math.cos(t)*r,y,math.sin(t)*r]); deep=1-.55*R.random()**2.4; c=b+q*s*deep
            if clip is not None: c=np.clip(c,clip[0],clip[1])
            rel=(c-mid)/half; e=np.linalg.norm(rel); inside=max(0,1-np.min(np.linalg.norm((c-B)/S,axis=1)+(np.all(B==b,axis=1))*9)) # закрыто соседними кочками
            z=size*(.72+R.random()*.56); d=nrm(q*np.array([1,.6,1])+rel*.35+np.array([0,.28-droop,0])+(R.random(3)-.5)*.9); a=nrm(np.cross(R.random(3)-.5,d)); bn=np.cross(a,d)
            sh=(.40+.60*min(1,deep*1.05))*(.70+.30*(q[1]+1)/2)*(.62+.38*min(1,e))*(1-.45*min(1,inside*1.6))*(.88+R.random()*.24); v=len(P); on=nrm(rel*np.array([1,.8,1])*.55+q*.6+np.array([0,.25,0]))
            for x,y2,bend in((-.36,-.5,0),(.36,-.5,0),(-.36,.02,.10),(.36,.02,.10),(-.36,.5,-.03),(.36,.5,-.03)): p=c+a*x*z+d*y2*z+bn*bend*z; p=p if W is None else np.clip(p,-np.array(W[0]),np.array(W[1])); P.append(p); N.append(on*.8+bn*.35); U.append((ux+(.5+x)*.47+.015,uy+(.5+y2)*.495+.002) if mat=='leaf' else (.03+(.5+x/.72*.94)*1.0*.94+.0,.01+(.5+y2)*.98)); C.append(sh)
            F+=[(v,v+1,v+3,v+2),(v+2,v+3,v+5,v+4)]
    return mesh(name,P,N,U,C,F,mat)
# ---------- ствол и ветки ----------
def wood(name,seed,top,nb,lean=.10,reach=1.4,rise=.17,thick=1.0,mat='bark',bare=0,first=.80):
    R=np.random.default_rng(seed); K=3.25; P,N,U,C,F=[],[],[],[],[]
    def tube(pts,rad,n):
        base=len(P); L=0; pts=[np.array(p,float) for p in pts]
        for i,p in enumerate(pts):
            f=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)])*np.array([1,K,1]); f=nrm(f); x=nrm(np.cross(np.array([0,0,1.]) if abs(f[2])<.9 else np.array([1.,0,0]),f)); z=np.cross(f,x)
            if i: L+=np.linalg.norm((p-pts[i-1])*np.array([1,K,1]))
            for j in range(n+1): a=j/n*2*math.pi; nx=x*math.cos(a)-z*math.sin(a); r=rad[i]*(1+((.25*abs(math.sin(a*2.5+seed)) if i==0 else .07*math.sin(a*2+i*1.9+seed)+.05*math.sin(a*3-i*1.3)) if n>8 else 0)); P.append(p+nx*r/np.array([1,K,1])); N.append(nx); U.append((j/n*max(1,round(rad[min(1,i)]*5)),L*.55)); C.append(1)
        for i in range(len(pts)-1):
            for j in range(n): a=base+i*(n+1)+j; F.append((a,a+1,a+n+2,a+n+1))
    m=int(4+top*2.2); w=np.cumsum((R.random((m+1,2))-.5)*lean,0); w-=w[0]; Y=[-.03,.07]+list(np.linspace(.35,top,m-1)); T=[(w[i][0]*min(1,Y[i]),Y[i],w[i][1]*min(1,Y[i])) for i in range(m+1)]; rd=[thick*max(.012,(.27 if i==0 else .205)*(1-max(0,y)/top)**.75+.006) for i,y in enumerate(Y)]; rd[0]=.27*thick; tube(T,rd,12)
    for k in range(nb):
        u=k/max(1,nb-1); y=first+(top*.90-first)*u**1.15+R.random()*.05; i=next(q for q,p in enumerate(T) if p[1]>y); a_,b_=np.array(T[i-1]),np.array(T[i]); o=a_+(b_-a_)*(y-a_[1])/(b_[1]-a_[1]); a=k*2.4+R.random(); l=reach*(1-.72*u)*(.72+R.random()*.45); c,s=math.cos(a),math.sin(a); up=rise*(.75+R.random()*.6); j=lambda:(R.random()-.5)*.16*l; r0=thick*.062*(1-.6*u)
        Q=[o,o+[c*l*.35,up*.55*l,s*l*.35],o+[c*l*.7+j(),up*1.25*l,s*l*.7+j()],o+[c*l,up*2*l,s*l]]; tube(Q,[r0,r0*.72,r0*.45,.007],6)
        if bare:
            for g in range(2): e=Q[1+g]; aa=a+(R.random()-.5)*2.2; ll=l*.45; tube([e,e+[math.cos(aa)*ll*.5,up*.7*ll+.03,math.sin(aa)*ll*.5],e+[math.cos(aa)*ll,up*2.2*ll+.05,math.sin(aa)*ll]],[r0*.45,r0*.3,.005],5)
    return mesh(name,P,N,U,C,F,mat)
# ---------- форма кроны: кочки внутри коробки ----------
def fill(W,seed,n,r,jut=.10,skew=(0,0),flat=.8):               # n кочек разного размера, углы коробки закрыты, края неровные
    R=np.random.default_rng(seed); H=np.array(W)/2; B=[((0,-.05*W[1],0),(H[0]*.72,H[1]*.80,H[2]*.72))]
    for i in range(n):
        a=i*2*math.pi/n*2.0+(i>=n/2)*.5+R.random()*.5; lev=-.42 if i<n/2 else .36; s=r*(.78+R.random()*.5); c=np.array([math.cos(a),0,math.sin(a)]); c/=max(abs(c[0]),abs(c[2]))**.75; d=c*(H-s*.72*np.array([1,0,1]))*(1+jut*(R.random()*2-.8)); B.append(((d[0]+skew[0],lev*H[1]*1.15+(R.random()-.5)*.3,d[2]+skew[1]),(s,s*flat,s)))
    B.append(((skew[0]*.5,H[1]*.62,skew[1]*.5),(H[0]*.62,H[1]*.45,H[2]*.62))); return B
def crest(y0,h,r0,shape,seed,n):                                # что растёт выше коробки: h метров, r0 ширина у основания
    R=np.random.default_rng(seed); B=[]
    for i in range(n): t=(i+.5)/n; w=r0*shape(t); a=i*2.4+R.random(); s=w*(.62+R.random()*.25); B.append(((math.cos(a)*w*.50,y0+h*t,math.sin(a)*w*.50),(s,max(s*.8,h/n*.85),s)))
    return B
tri=0; T0=(2.5,2.2,2.5); L0=(4,2.5,4); dome=lambda t:math.sqrt(max(.12,1-t**3.2)); cone=lambda t:1-.86*t; egg=lambda t:math.sqrt(max(.10,1-(.97*t)**3))*(.86+.14*math.sin(min(1,t*2)*1.57)); col=lambda t:(1-.75*max(0,t-.55)/.45)
#   имя, клетка, n кочек низ, рост над коробкой, форма верха, ширина верха, материал, кора, наклон, размер карточки, свисание
SP=[('oak1',1,9,1.3,dome,2.05,'leaf','bark',.22,1.30,0),('oak2',1,8,.35,dome,2.15,'leaf','bark',.40,1.36,.05),('ash',0,8,2.7,egg,1.95,'leaf','bark',.24,1.06,0),('birch',2,9,3.5,egg,1.60,'leaf','birch',.26,1.12,.55),
    ('poplar',2,8,6.2,col,1.35,'leaf','bark',.05,1.10,-.45),('pine',0,9,3.9,cone,1.75,'pine','bark',.06,.86,.10),('aspen',3,8,1.6,dome,1.85,'leaf','birch',.30,1.18,.1),('snag',0,8,0,dome,1.0,'leaf','bark',.36,1.22,0)]
for i,(nm,cell,nl,ext,sh,rw,mat,bark,lean,cs,dr) in enumerate(SP):
    s=100+i*17; R=np.random.default_rng(s); sk=(R.random()-.5)*.35,(R.random()-.5)*.35
    tri+=2*leaves(nm+'_low',fill(L0,s,nl,1.02,.10,sk),{'ash':300,'pine':430}.get(nm,225),cs*1.04,cell,s,dr,W=((2.3,1.55,2.3),(2.3,1.45,2.3)),mat=mat)
    tw=2.5+max(0,rw-1.1)*1.35; B=fill((tw,2.2,tw),s+3,7,.86,.10,(sk[0]*.5,sk[1]*.5)); n={'ash':200,'pine':270}.get(nm,150)
    if ext: k=max(2,round(ext*1.25)+1); B+=crest(.85,ext+.25,rw,sh,s+5,k); n+=int(26+ext*rw*20)
    tri+=2*leaves(nm+'_top',B,n,cs*.94,cell,s+7,dr,W=((1.35+rw*.45,1.30,1.35+rw*.45),(1.35+rw*.45,1.30 if not ext else 99,1.35+rw*.45)),mat=mat)
    h=2.32+(ext/3.25 if nm!='snag' else 1.25); tri+=2*wood(nm+'_wood',400+i,h*.985,{'pine':16,'poplar':17,'birch':14,'snag':15}.get(nm,11),lean,{'poplar':.95,'pine':1.35,'birch':1.25}.get(nm,1.5),{'poplar':.42,'birch':.26,'pine':.04}.get(nm,.17),{'birch':.80,'poplar':.95}.get(nm,1),bark,nm=='snag')
for i in range(4): c=(0,2,1,3)[i]; tri+=2*leaves(f'bush{i}',fill((1.9,1.1,1.9),300+i,7,.46,.16,(0,0),.85),100,.78,c,300+i,W=((1.12,.56,1.12),(1.12,.72,1.12)))
# дальние деревья: одно целое, высота 1 от земли до верха
for i,(w,sh,c,m) in enumerate(((.42,dome,1,'leaf'),(.30,egg,2,'leaf'),(.17,col,2,'leaf'),(.36,dome,0,'leaf'))):
    B=[((0,.42,0),(w*.75,.22,w*.75))]+[((math.cos(a)*w*.55,.40+.1*math.sin(a*3),math.sin(a)*w*.55),(w*.5,.17,w*.5)) for a in(0,1.3,2.5,3.8,5.1)]+crest(.55,.40,w*.85,sh,900+i,3); tri+=2*leaves(f'far{i}',B,46,.26,c,900+i)
bpy.ops.object.select_all(action='SELECT'); f=HERE+'/../assets/trees.glb'; bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',export_animations=False,export_materials='PLACEHOLDER',export_vertex_color='ACTIVE',export_all_vertex_colors=True,export_normals=True); print('треугольников',tri,os.path.getsize(f)//1024,'КБ')
# ---------- веточка сосны: рисуем иглы ----------
K=2; S=1024; R=np.random.default_rng(5); A=np.zeros((S*K,S*K,4),'u1'); im=Image.fromarray(A); d=ImageDraw.Draw(im); g=[]
def twig(p,ang,l,w,dep):
    n=int(l/11); q=np.array(p,float); an=ang
    for i in range(n):
        an+=(R.random()-.5)*.05; e=q+np.array([math.cos(an),-math.sin(an)])*l/n; g.append((0,q.copy(),e.copy(),w*(1-.6*i/n),None)); t=i/n
        if t>.18 or dep:
            for s in(-1,1):
                for _ in range(3): a=an+s*(.45+R.random()*.75); L=(62+R.random()*46)*(1-.35*t*t); b=q+np.array([math.cos(a+s*-.12),-math.sin(a+s*-.12)])*L*.55; c=b+np.array([math.cos(a-s*.28),-math.sin(a-s*.28)])*L*.45; g.append((1,q.copy(),b,c,R.random()))
        if dep==0 and i>n*.16 and i%int(n*.105)==0 and i<n*.88:
            for s in(-1,1): twig(q,an+s*(.72+R.random()*.25),l*(.46*(1-.55*t)),w*.5,1)
        q=e
    for _ in range(14): a=an+(R.random()-.5)*1.3; b=q+np.array([math.cos(a),-math.sin(a)])*70; g.append((1,q.copy(),b,b,R.random()))
twig((S/2,S-6),math.pi/2,S*.86,13,0); sc=lambda p:tuple((np.array(p)*K).tolist())
for k in [x for x in g if x[0]==1 and x[4]<.5]+[x for x in g if x[0]==0]+[x for x in g if x[0]==1 and x[4]>=.5]:
    if k[0]==0: d.line([sc(k[1]),sc(k[2])],fill=(74,52,34,255),width=int(max(3,k[3])*K))
    else: v=.55+.65*k[4]; d.line([sc(k[1]),sc(k[2]),sc(k[3])],fill=(int(58*v+8),int(88*v+10),int(38*v+8),255),width=int(3.0*K),joint='curve')
im=im.resize((S,S),Image.LANCZOS); a=np.array(im).astype(float); m=a[...,3:]/255; bg=np.array(Image.fromarray((np.where(m>.3,a[...,:3],0)).astype('u1')).filter(ImageFilter.GaussianBlur(9)),float); bm=np.array(Image.fromarray((np.where(m[...,0]>.3,255,0)).astype('u1')).filter(ImageFilter.GaussianBlur(9)),float)[...,None]/255; a[...,:3]=np.where(m>.6,a[...,:3],np.where(bm>.02,bg/np.maximum(bm,.02),np.array([48,70,34]))); Image.fromarray(np.clip(a,0,255).astype('u1')).save(HERE+'/../assets/pine.webp',quality=88,exact=True)
