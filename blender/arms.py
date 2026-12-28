# Руки для вида из глаз: те же, что у бойца, но подробнее. python arms.py hi.blend -> ../assets/arms.glb (суставы те же, что в man.py)
import bpy,sys,os,math,time,numpy as np; from mathutils import Vector,Matrix
from PIL import Image,ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__)); HI=sys.argv[-1]; T0=time.time(); TMP='/tmp/arm_tex'; os.makedirs(TMP,exist_ok=True); S=.95; FACES=22000
SH,WR=Vector((-.02,.185,.455)),Vector((.045,.487,.118)); EL=SH.lerp(WR,.52)+Vector((-.03,.004,.004)); TIP=Vector((.075,.584,-.006))
bpy.ops.wm.open_mainfile(filepath=HI); hi=bpy.data.objects['hi']; VL=bpy.context.view_layer; sc=bpy.context.scene
def only(*a): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in a]; VL.objects.active=a[-1]
def co(me): c=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',c); return c.reshape(-1,3).astype('f8')
def cut(ob):
    P=co(ob.data); Q=P.copy(); Q[:,1]=np.abs(Q[:,1]); pts=[np.array(p) for p in(SH,EL,WR,TIP)]; d=np.full(len(P),9.)
    for a,b in zip(pts,pts[1:]): v=b-a; t=np.clip((Q-a)@v/(v@v),0,1); d=np.minimum(d,np.linalg.norm(Q-a-t[:,None]*v,axis=1))
    bad=~((Q[:,1]>.262)&(d<.105)); ob.data.vertices.foreach_set('select',bad); only(ob); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='VERT'); bpy.ops.mesh.delete(type='VERT'); bpy.ops.object.mode_set(mode='OBJECT')
P=co(hi.data); hi.data.vertices.foreach_set('select',np.zeros(len(P),bool)); hi.data.polygons.foreach_set('select',np.zeros(len(hi.data.polygons),bool)); hi.data.edges.foreach_set('select',np.zeros(len(hi.data.edges),bool)); cut(hi); print('руки',len(hi.data.polygons))
only(hi); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='LOOSE'); bpy.ops.object.mode_set(mode='OBJECT'); L=[o for o in sc.objects if o.type=='MESH']; big=[o for o in L if len(o.data.polygons)>3000]; [bpy.data.objects.remove(o) for o in L if o not in big]; only(*big); bpy.ops.object.join() if len(big)>1 else 0; hi=VL.objects.active; print('кусков',len(big),len(hi.data.polygons))
lo=hi.copy(); lo.data=hi.data.copy(); sc.collection.objects.link(lo); only(lo); m=lo.modifiers.new('d','DECIMATE'); m.ratio=FACES/len(lo.data.polygons); bpy.ops.object.modifier_apply(modifier='d')
while len(lo.data.uv_layers): lo.data.uv_layers.remove(lo.data.uv_layers[0])
lo.data.uv_layers.new(name='UVMap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.0025); bpy.ops.object.mode_set(mode='OBJECT')
if 'custom_normal' in lo.data.attributes: lo.data.attributes.remove(lo.data.attributes['custom_normal'])
if 'sharp_edge' in lo.data.attributes: lo.data.attributes.remove(lo.data.attributes['sharp_edge'])
for q in lo.data.polygons: q.use_smooth=True
# ---------- картинки 2048: цвет и рельеф ----------
m=bpy.data.materials.new('b'); m.use_nodes=True; lo.data.materials.clear(); lo.data.materials.append(m); sc.render.engine='CYCLES'; sc.cycles.samples=4; hi.hide_render=lo.hide_render=False
for kind in('DIFFUSE','NORMAL'):
    im=bpy.data.images.new(kind,2048,2048,is_data=kind=='NORMAL'); q=m.node_tree.nodes.new('ShaderNodeTexImage'); q.image=im; m.node_tree.nodes.active=q; only(hi,lo); kw=dict(pass_filter={'COLOR'}) if kind=='DIFFUSE' else {}
    bpy.ops.object.bake(type=kind,use_selected_to_active=True,cage_extrusion=.006,max_ray_distance=.02,margin=8,**kw); im.filepath_raw=f'{TMP}/{kind}.png'; im.file_format='PNG'; im.save()
bpy.data.objects.remove(hi); print('запечено',time.time()-T0)
Image.open(TMP+'/DIFFUSE.png').convert('RGB').filter(ImageFilter.UnsharpMask(2,60,2)).save(TMP+'/c.png')
# ---------- веса: вдоль руки, плавно в локте и запястье ----------
me=lo.data; n=len(me.vertices); P=co(me); s=np.sign(P[:,1]); Q=P.copy(); Q[:,1]*=s; sm=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); un=lambda v:np.array(v)/np.linalg.norm(v)
hw=sm(-.028,.022,(Q-np.array(WR))@un(TIP-WR+(WR-EL).normalized()*.14)); fw=sm(-.05,.05,(Q-np.array(EL))@un((WR-EL).normalized()+(EL-SH).normalized())); W={}
for k,z in(('L',s>0),('R',s<0)): W['hand'+k]=hw*z; W['farm'+k]=(1-hw)*fw*z; W['uarm'+k]=(1-hw)*(1-fw)*z
# ---------- пальцы обхватывают оружие ----------
for g in(1,-1):
    f=lambda v:np.array([v[0],v[1]*g,v[2]]); wr,tip=f(WR),f(TIP); d=un(tip-wr); th=np.array([1.,0,0]); th-=d*(d@th); th=un(th); pn=np.cross(d,th); pn*=np.sign(-pn[1]*g)
    h=np.where((s==g)&(hw>.5))[0]; q=P[h]-wr; a,t,p=q@d,q@th,q@pn; K=.088; r=.036; thumb=(a>.02)&(a<.118)&(t>.030+(a-.05)*.25)&(t>.036); fin=(a>K)&~thumb; mid=np.median(p[fin])
    idx=sm(.012,.022,t)*(g<0)                                  # указательный правой лежит у спуска
    ang=np.clip((a-K)/r,0,2.6)*(1-.62*idx); hh=p-mid; ex=np.maximum(0,(a-K)-2.6*r); rr=r/(1-.62*idx)
    a2=np.where(fin,K+(rr-hh)*np.sin(ang)+ex*np.cos(ang),a); p2=np.where(fin,mid+rr-(rr-hh)*np.cos(ang)+ex*np.sin(ang),p); c=np.where(thumb,np.clip((a-.03)/.05,0,1)*.75,0)
    p3=np.where(thumb,p2+np.sin(c)*(a2-.02)*.9,p2); t3=np.where(thumb,t-(1-np.cos(c))*.05-np.sin(c)*.010,t); P[h]=wr+a2[:,None]*d+t3[:,None]*th+p3[:,None]*pn
me.vertices.foreach_set('co',P.astype('f4').ravel()); me.update()
ar=bpy.data.objects.new('rig',bpy.data.armatures.new('rig')); sc.collection.objects.link(ar); only(ar); bpy.ops.object.mode_set(mode='EDIT')
for g,k in((1,'L'),(-1,'R')):
    f=lambda v:(v[0],v[1]*g,v[2]); pr=None
    for nme,a,b in(('uarm',SH,EL),('farm',EL,WR),('hand',WR,TIP)): e=ar.data.edit_bones.new(nme+k); e.head=f(a); e.tail=f(b); e.parent=pr; pr=e
bpy.ops.object.mode_set(mode='OBJECT')
for k,w in W.items():
    vg=lo.vertex_groups.new(name=k); [vg.add([int(i)],float(w[i]),'REPLACE') for i in np.where(w>.004)[0]]
M=Matrix.Translation((0,0,.9*S))@Matrix.Scale(S,4)@Matrix.Rotation(math.pi/2,4,'Z'); me.transform(M); ar.data.transform(M); lo.parent=ar; lo.name=me.name='arms'; lo.modifiers.new('a','ARMATURE').object=ar
m=bpy.data.materials.new('arms'); m.use_nodes=True; t=m.node_tree; b=[q for q in t.nodes if q.type=='BSDF_PRINCIPLED'][0]; b.inputs['Roughness'].default_value=.78; me.materials.clear(); me.materials.append(m)
c=t.nodes.new('ShaderNodeTexImage'); c.image=bpy.data.images.load(TMP+'/c.png'); t.links.new(c.outputs[0],b.inputs['Base Color']); q=t.nodes.new('ShaderNodeTexImage'); q.image=bpy.data.images.load(TMP+'/NORMAL.png'); q.image.colorspace_settings.name='Non-Color'; nm=t.nodes.new('ShaderNodeNormalMap'); t.links.new(q.outputs[0],nm.inputs[1]); t.links.new(nm.outputs[0],b.inputs['Normal'])
only(lo,ar); bpy.ops.export_scene.gltf(filepath=HERE+'/../assets/arms.glb',export_format='GLB',use_selection=True,export_yup=True,export_image_format='WEBP',export_image_quality=86,export_animations=False,export_skins=True,export_rest_position_armature=True)
print('граней',len(me.polygons),'КБ',os.path.getsize(HERE+'/../assets/arms.glb')//1024,time.time()-T0)
