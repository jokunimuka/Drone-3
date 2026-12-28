# Оружие из Magnific: выпрямить, привести к размеру, упростить до игрового числа граней, перенести рельеф и цвет, добавить карту металла,
# отрезать подвижную часть (цевьё дробовика, кассету сеткомёта). Запуск: python magnific.py shotgun|net model.glb [размер] -> ../assets/shotgun.glb | net.glb
import bpy, bmesh, sys, os, math, time
import numpy as np
from mathutils import Matrix
KIND,SRC=sys.argv[1:3]; GUN=KIND=='shotgun'; SIZE=int(sys.argv[3]) if len(sys.argv)>3 else 4096; HERE=os.path.dirname(os.path.abspath(__file__)); T0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=SRC); hi=[o for o in bpy.data.objects if o.type=='MESH'][0]; sc=bpy.context.scene
bpy.context.view_layer.objects.active=hi; hi.select_set(True); bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(); me=hi.data
def V(): a=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',a); return a.reshape(-1,3)
me.transform(Matrix.Rotation(math.pi,4,'Z')); v=V(); L=np.ptp(v[:,1]); y1=v[:,1].max()
if GUN: # верхняя линия ствола даёт наклон
    ys=[];zs=[]
    for f in np.linspace(.06,.38,17): q=v[abs(v[:,1]-(y1-f*L))<.002*L]; ys.append(y1-f*L); zs.append(np.percentile(q[:,2],97))
    k=np.polyfit(ys,zs,1)[0]; me.transform(Matrix.Rotation(-math.atan(k),4,'X')); print('наклон ствола, градусов',round(math.degrees(math.atan(k)),2))
    v=V(); s=1.0592/np.ptp(v[:,1]); me.transform(Matrix.Scale(s,4)); v=V(); q=v[abs(v[:,1]-(v[:,1].max()-.02))<.004]; mid=v[(v[:,1]>v[:,1].max()-.3)]
    me.transform(Matrix.Translation((-np.median(mid[:,0]),.6872-v[:,1].max(),.0263-np.percentile(v[abs(v[:,1]-(v[:,1].max()-.2))<.004][:,2],90))));
else:   # длина 0,60 м, середина рукоятки у z=.045, ось трубы в нуле
    me.transform(Matrix.Scale(.60/L,4)); v=V(); tube=v[(v[:,1]<v[:,1].max()-.26)&(v[:,1]>v[:,1].max()-.30)]; hw=np.percentile(abs(tube[:,0]-np.median(tube[:,0])),99); w=tube[abs(tube[:,0]-np.median(tube[:,0]))>hw*.9]; me.transform(Matrix.Translation((-np.median(tube[:,0]),.452-v[:,1].max(),-np.median(w[:,2])))); print('радиус трубы',hw)
v=V(); print('размер, м',np.ptp(v,axis=0).round(4),v.min(0).round(4),v.max(0).round(4))
lo=hi.copy(); lo.data=me.copy(); lo.name=KIND; sc.collection.objects.link(lo); hi.select_set(False); lo.select_set(True); bpy.context.view_layer.objects.active=lo
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-6); bpy.ops.object.mode_set(mode='OBJECT')
m=lo.modifiers.new('d','DECIMATE'); m.ratio=37000/len(lo.data.polygons); bpy.ops.object.modifier_apply(modifier='d'); lo.data.shade_smooth(); print('граней',len(lo.data.polygons),round(time.time()-T0),flush=True)
while lo.data.uv_layers: lo.data.uv_layers.remove(lo.data.uv_layers[0])
lo.data.uv_layers.new(name='UVMap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66),area_weight=.4); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.001,rotate=True,shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
a=hi.data.materials[0]; t=a.node_tree; tx=[n for n in t.nodes if n.type=='TEX_IMAGE'][0]; e=t.nodes.new('ShaderNodeEmission'); t.links.new(tx.outputs[0],e.inputs[0]); out=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]; t.links.new(e.outputs[0],out.inputs[0])
b=bpy.data.materials.new(KIND); b.use_nodes=True; lo.data.materials.clear(); lo.data.materials.append(b); bt=b.node_tree; P=[n for n in bt.nodes if n.type=='BSDF_PRINCIPLED'][0]
sc.render.engine='CYCLES'; sc.cycles.use_denoising=False; hi.select_set(True)
def bake(n,k,col):
    im=bpy.data.images.new(n,SIZE,SIZE,alpha=False); im.colorspace_settings.name='sRGB' if col else 'Non-Color'; q=bt.nodes.new('ShaderNodeTexImage'); q.image=im; bt.nodes.active=q; q.select=True; sc.cycles.samples=4
    bpy.ops.object.bake(type=k,use_selected_to_active=True,cage_extrusion=.004,max_ray_distance=.010,margin=6); print(n,round(time.time()-T0),flush=True); return im,q
C,cq=bake('color','EMIT',True); N,nq=bake('normal','NORMAL',False)
# в файле Magnific нет карты металла: выводим её из цвета. Тёмное и серое это сталь, жёлтое латунь, остальное дерево, резина и пластик
p=np.empty(SIZE*SIZE*4,'f4'); C.pixels.foreach_get(p); c=p.reshape(-1,4)[:,:3]; mx=c.max(1); mn=c.min(1); sat=(mx-mn)/(mx+1e-4); st=lambda x,l,h: (lambda t:t*t*(3-2*t))(np.clip((x-l)/(h-l),0,1))
if GUN: steel=1-st(sat,.20,.36); brass=st(sat,.30,.42)*st(c[:,1]/(c[:,0]+1e-4),.62,.70)*st(mx,.38,.5); metal=np.clip(np.maximum(steel*.9,brass),0,1); rough=.55-.10*metal-.18*st(mx,.35,.75)*metal
else: chip=st(mx,.50,.66)*(1-st(sat,.16,.30)); metal=chip*.8; rough=.62-.22*chip+.08*st(mx,.10,.02)
MR=bpy.data.images.new('orm',SIZE,SIZE,alpha=False); MR.colorspace_settings.name='Non-Color'; p[0::4]=1; p[1::4]=rough; p[2::4]=metal; p[3::4]=1; MR.pixels.foreach_set(p); MR.update()
for i in (C,N,MR): i.pack()
bt.links.new(cq.outputs[0],P.inputs['Base Color']); nm=bt.nodes.new('ShaderNodeNormalMap'); bt.links.new(nq.outputs[0],nm.inputs['Color']); bt.links.new(nm.outputs[0],P.inputs['Normal']); q=bt.nodes.new('ShaderNodeTexImage'); q.image=MR; sp=bt.nodes.new('ShaderNodeSeparateColor'); bt.links.new(q.outputs[0],sp.inputs[0]); bt.links.new(sp.outputs[1],P.inputs['Roughness']); bt.links.new(sp.outputs[2],P.inputs['Metallic'])
bpy.data.objects.remove(hi); bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); bpy.context.view_layer.objects.active=lo; me=lo.data; me.name=KIND
F=np.array([p.center for p in me.polygons]); x,y,z=F.T
mv=(y>.2625)&(y<.4685)&(z<.012)&(np.hypot(x,z-.0135)>.0172) if GUN else y>.2335
me.polygons.foreach_set('select',mv); bpy.context.tool_settings.mesh_select_mode=(False,False,True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT'); mo=[o for o in bpy.context.selected_objects if o is not lo][0]; mo.name=mo.data.name='pump' if GUN else 'net_head'
# под отрезанной частью: труба магазина или заглушка, цвет берём из тёмной стали на картинке
c=p.reshape(-1,4); a=np.empty(SIZE*SIZE*4,'f4'); C.pixels.foreach_get(a); c=a.reshape(SIZE,SIZE,4)[::16,::16,:3]; m=c.max(2); t=np.argwhere((m>.03)&(m<.11)&(m-c.min(2)<.02)); g=[q for q in t if 3<q[0]<SIZE//16-3 and 3<q[1]<SIZE//16-3 and (abs(m[q[0]-2:q[0]+3,q[1]-2:q[1]+3]-m[q[0],q[1]])<.03).all()]; q=g[len(g)//2] if g else t[len(t)//2]; uv=((q[1]+.5)*16/SIZE,(q[0]+.5)*16/SIZE)
bm=bmesh.new(); bm.from_mesh(me); U=bm.loops.layers.uv.verify()
def tube(r,y0,y1,z0,n=28,cap=False):
    A,B=[[bm.verts.new((r*math.cos(i*2*math.pi/n),y,z0+r*math.sin(i*2*math.pi/n))) for i in range(n)] for y in(y0,y1)]; fs=[bm.faces.new((A[i],B[i],B[(i+1)%n],A[(i+1)%n])) for i in range(n)]; fs+= [bm.faces.new(B)] if cap else []
    for f in fs:
        f.smooth=len(f.verts)==4
        for l in f.loops: l[U].uv=uv
if GUN: tube(.0164,.255,.480,-.0310); tube(.0142,.245,.490,.0122)
else: tube(.0330,.200,.2340,0,32,True)
bmesh.ops.recalc_face_normals(bm,faces=[f for f in bm.faces][-60:]); bm.to_mesh(me); bm.free()
bpy.ops.object.select_all(action='SELECT'); O=os.path.join(HERE,'..','assets',KIND+'.glb'); bpy.ops.export_scene.gltf(filepath=O,export_format='GLB',use_selection=True,export_image_format='WEBP',export_image_quality=86,export_animations=False); print(os.path.getsize(O)//1024,'КБ',round(time.time()-T0),'с')
