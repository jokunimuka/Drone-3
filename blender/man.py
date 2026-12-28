# Боец: из подробной модели (Magnific, 2 млн граней) делает игровую с суставами. python man.py hi.blend lo.blend -> ../assets/man.glb, man.blend
# hi: сшитая исходная модель, 1,8 м, лицом к +x; lo: она же после упрощения до 26 тыс. граней (модификатор Decimate).
import bpy,sys,os,math,time,json,numpy as np; from mathutils import Vector,Matrix
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); HI,LO=sys.argv[-2:]; T0=time.time(); TMP='/tmp/man_tex'; os.makedirs(TMP,exist_ok=True); S=.95
bpy.ops.wm.open_mainfile(filepath=LO); hi,lo=bpy.data.objects['hi'],bpy.data.objects['low']; sc=bpy.context.scene; VL=bpy.context.view_layer
def only(*a): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in a]; VL.objects.active=a[-1]
# ---------- карта рельефа с подробной модели ----------
if not os.path.exists(TMP+'/n.png') or '--bake' in sys.argv:
    im=bpy.data.images.new('n',2048,2048,is_data=True); m=lo.data.materials[0].copy(); lo.data.materials[0]=m; m.use_nodes=True; q=m.node_tree.nodes.new('ShaderNodeTexImage'); q.image=im; m.node_tree.nodes.active=q
    sc.render.engine='CYCLES'; sc.cycles.samples=4; only(hi,lo); hi.hide_render=lo.hide_render=False; b=sc.render.bake; b.use_selected_to_active=True; b.cage_extrusion=.012; b.max_ray_distance=.03; b.margin=6
    bpy.ops.object.bake(type='NORMAL',use_selected_to_active=True,cage_extrusion=.012,max_ray_distance=.03,margin=6); im.filepath_raw=TMP+'/n.png'; im.file_format='PNG'; im.save(); print('рельеф',time.time()-T0)
    src=[i for i in bpy.data.images if i.name.startswith('Color')][0]; src.save(filepath=TMP+'/c.jpg'); Image.open(TMP+'/c.jpg').convert('RGB').resize((2048,2048),1).save(TMP+'/c.png')
bpy.data.objects.remove(hi)
# ---------- суставы, в метрах исходной модели (x вперёд, y влево, z вверх) ----------
J=dict(pelvis=(-.01,0,.04),spine=(-.01,0,.16),chest=(-.01,0,.30),head=(-.03,0,.60)); 
SH,WR=Vector((-.02,.185,.455)),Vector((.045,.487,.118)); EL=SH.lerp(WR,.52)+Vector((-.03,.004,.004)); TIP=Vector((.075,.584,-.006))
for s,k in((1,'L'),(-1,'R')):
    f=lambda v:(v[0],v[1]*s,v[2]); J.update({'uarm'+k:f(SH),'farm'+k:f(EL),'hand'+k:f(WR),'thigh'+k:f((-.0,.105,.0)),'shin'+k:f((-.005,.158,-.38)),'foot'+k:f((-.05,.195,-.75))})
TAIL=dict(pelvis='spine',spine='chest',chest='head'); 
for k in 'LR': TAIL.update({'uarm'+k:'farm'+k,'farm'+k:'hand'+k,'thigh'+k:'shin'+k,'shin'+k:'foot'+k})
END=dict(head=(-.03,0,.88),handL=tuple(TIP),handR=(TIP.x,-TIP.y,TIP.z),footL=(.12,.23,-.87),footR=(.12,-.23,-.87)); PAR=dict(spine='pelvis',chest='spine',head='chest')
for k in 'LR': PAR.update({'uarm'+k:'chest','farm'+k:'uarm'+k,'hand'+k:'farm'+k,'thigh'+k:'pelvis','shin'+k:'thigh'+k,'foot'+k:'shin'+k})
ar=bpy.data.objects.new('rig',bpy.data.armatures.new('rig')); sc.collection.objects.link(ar); only(ar); bpy.ops.object.mode_set(mode='EDIT')
for n,p in J.items(): b=ar.data.edit_bones.new(n); b.head=p; b.tail=END.get(n) or J[TAIL[n]]
for n,p in PAR.items(): ar.data.edit_bones[n].parent=ar.data.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT'); only(lo,ar); bpy.ops.object.parent_set(type='ARMATURE_AUTO')
N=list(J); me=lo.data; n=len(me.vertices); W=np.zeros((n,len(N))); gi={g.index:N.index(g.name) for g in lo.vertex_groups}
for v in me.vertices:
    for g in v.groups: W[v.index,gi[g.group]]=g.weight
P=np.array([v.co for v in me.vertices]); print('без веса',(W.sum(1)<1e-4).sum(),'из',n)
seg=lambda a,b:np.linalg.norm(P-(np.array(a)+np.clip(((P-a)@(np.subtract(b,a)))/np.dot(np.subtract(b,a),np.subtract(b,a)),0,1)[:,None]*np.subtract(b,a)),axis=1)
D=np.stack([seg(J[k],END.get(k) or J[TAIL[k]]) for k in N],1); z0=W.sum(1)<1e-4; W[z0]=0; W[z0,D[z0].argmin(1)]=1
I=N.index; ay=np.abs(P[:,1]); x,z=P[:,0],P[:,2]; smooth=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
# подсумки и ремень держатся за таз, жилет и рюкзак за грудь
def move(mask,frm,to): 
    for f in frm: W[:,I(to)]+=W[:,I(f)]*mask; W[:,I(f)]*=1-mask
legs=['thighL','thighR','shinL','shinR']; move(smooth(-.03,.03,z),legs,'pelvis')
arms=['uarmL','uarmR','farmL','farmR','handL','handR']; body=(1-smooth(.150,.205,ay-np.clip((z-.30)*.1,0,.03)))*(z>.02); move(body,arms,'chest')
up=smooth(.17,.30,z)*(ay<.21); move(up,['spine','pelvis'],'chest'); bag=(x<-.13)&(z>.12); move(bag*1.,['spine','pelvis','head'],'chest')
move((z>.63)*1.,['chest'],'head'); hp=(z<.57)*1.; move(hp,['head'],'chest')
belt=1-smooth(.10,.16,z); move(belt*(z>-.03)*(ay<.26),['spine','chest'],'pelvis')
# сгладить переходы по сетке
ed=np.array([e.vertices[:] for e in me.edges]); deg=np.bincount(ed.ravel(),minlength=n)[:,None]
for _ in range(6): 
    A=np.zeros_like(W); np.add.at(A,ed[:,0],W[ed[:,1]]); np.add.at(A,ed[:,1],W[ed[:,0]]); W=.5*W+.5*A/np.maximum(deg,1)
o=np.argsort(-W,1)[:,4:]; np.put_along_axis(W,o,0,1); W/=W.sum(1,keepdims=True)
# ---------- пальцы согнуты вокруг оружия ----------
for s in(1,-1):
    f=lambda v:np.array([v[0],v[1]*s,v[2]]); wr,tip=f(WR),f(TIP); d=(tip-wr)/np.linalg.norm(tip-wr); th=np.array([1.,0,0]); th-=d*(d@th); th/=np.linalg.norm(th); pn=np.cross(d,th)*s; pn*=np.sign(-pn[1]*s) # ладонь смотрит к телу
    h=np.where(W[:,I('hand'+('L' if s>0 else 'R'))]>.5)[0]; q=P[h]-wr; a,t,p=q@d,q@th,q@pn; print('кисть',len(h),'вдоль',a.min(),a.max(),'поперёк',t.min(),t.max(),'толщина',p.min(),p.max())
    K=.088; r=.036; mid=np.median(p[a>K]); thumb=(t>.036+.10*np.maximum(0,.0-a))&(a>.02)&(a<.118)&(t>.030+(a-.05)*.25); fin=(a>K)&~thumb; ang=np.clip((a-K)/r,0,2.6); hh=p-mid; extra=np.maximum(0,(a-K)-2.6*r)
    a2=np.where(fin,K+(r-hh)*np.sin(ang)+extra*np.cos(ang),a); p2=np.where(fin,mid+r-(r-hh)*np.cos(ang)+extra*np.sin(ang),p)
    c=np.where(thumb,np.clip((a-.03)/.05,0,1)*.75,0); a3=a2; p3=np.where(thumb,p2+np.sin(c)*(a2-.02)*.9,p2); t3=np.where(thumb,t-(1-np.cos(c))*.05-np.sin(c)*.010,t); P[h]=wr+a3[:,None]*d+t3[:,None]*th+p3[:,None]*pn
me.vertices.foreach_set('co',P.astype('f4').ravel()); me.update()
for g in lo.vertex_groups:
    k=gi[g.index]; g.remove(range(n)); 
    for i in np.where(W[:,k]>.004)[0]: g.add([int(i)],float(W[i,k]),'REPLACE')
# ---------- размеры игры: рост 1,71, лицом в -z ----------
M=Matrix.Translation((0,0,.9*S))@Matrix.Scale(S,4)@Matrix.Rotation(math.pi/2,4,'Z'); lo.parent=None; me.transform(M); lo.matrix_world=Matrix(); ar.data.transform(M); lo.parent=ar; lo.name=me.name='man'
for q in me.polygons: q.use_smooth=True
if me.attributes.get('sharp_edge'): me.attributes.remove(me.attributes['sharp_edge'])
try: me.free_normals_split()
except Exception: pass
if 'custom_normal' in me.attributes: me.attributes.remove(me.attributes['custom_normal'])
m=bpy.data.materials.new('man'); m.use_nodes=True; t=m.node_tree; b=[q for q in t.nodes if q.type=='BSDF_PRINCIPLED'][0]; b.inputs['Roughness'].default_value=.82; me.materials.clear(); me.materials.append(m)
c=t.nodes.new('ShaderNodeTexImage'); c.image=bpy.data.images.load(TMP+'/c.png'); t.links.new(c.outputs[0],b.inputs['Base Color']); q=t.nodes.new('ShaderNodeTexImage'); q.image=bpy.data.images.load(TMP+'/n.png'); q.image.colorspace_settings.name='Non-Color'; nm=t.nodes.new('ShaderNodeNormalMap'); t.links.new(q.outputs[0],nm.inputs[1]); t.links.new(nm.outputs[0],b.inputs['Normal'])
only(lo,ar); bpy.ops.export_scene.gltf(filepath=HERE+'/../assets/man.glb',export_format='GLB',use_selection=True,export_yup=True,export_image_format='WEBP',export_image_quality=84,export_animations=False,export_skins=True,export_tangents=False,export_rest_position_armature=True)
zz=[(M@Vector(p)).z for p in P]; print('рост',max(zz)-min(zz),'граней',len(me.polygons),'КБ',os.path.getsize(HERE+'/../assets/man.glb')//1024,time.time()-T0)
for q in list(bpy.data.images): 
    if not q.users: bpy.data.images.remove(q)
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=HERE+'/man.blend',compress=True)
