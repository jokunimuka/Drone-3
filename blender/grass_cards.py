# Картинка с пучками травы для assets/grass.webp: снимки объёмной травы с polyhaven.com (CC0) сбоку.
# python grass_cards.py <папка со скачанными моделями>
import bpy,sys,random,math,os,numpy as np
from PIL import Image
SRC=sys.argv[-1]; OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','grass.webp'); R=random.Random(9); S=.52; PX=512
bpy.ops.wm.read_factory_settings(use_empty=True); K={}
def load(a):
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{SRC}/{a}/m.gltf')
    for o in set(bpy.data.objects)-old:
        if o.type=='MESH': K[o.name]=o.data
def mat(name,col,alpha,mul=(1,1,1)):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; o=N('ShaderNodeOutputMaterial'); d=N('ShaderNodeBsdfDiffuse'); tl=N('ShaderNodeBsdfTranslucent'); a1=N('ShaderNodeMixShader'); a1.inputs[0].default_value=.4; tr=N('ShaderNodeBsdfTransparent'); mx=N('ShaderNodeMixShader')
    c=N('ShaderNodeTexImage'); c.image=bpy.data.images.load(col); q=N('ShaderNodeVectorMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=mul; t.links.new(c.outputs[0],q.inputs[0]); [t.links.new(q.outputs[0],s.inputs[0]) for s in(d,tl)]; t.links.new(d.outputs[0],a1.inputs[1]); t.links.new(tl.outputs[0],a1.inputs[2])
    al=N('ShaderNodeTexImage'); al.image=bpy.data.images.load(alpha); al.image.colorspace_settings.name='Non-Color'; t.links.new(al.outputs[0],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(a1.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0]); return m
G='grass_medium_01 grass_medium_02 weed_plant_02 dandelion_01'.split(); [load(a) for a in G]
M={a:mat(a,f'{SRC}/{a}/textures/{a}_diff_1k.jpg',f'{SRC}/{a}/Alpha.png') for a in G}; D={a:mat(a+'_dry',f'{SRC}/{a}/dry_diff.png',f'{SRC}/{a}/Alpha.png') for a in G[:2]}
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=False; sc.cycles.transparent_max_bounces=40; sc.render.film_transparent=True; sc.render.resolution_x=sc.render.resolution_y=PX; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.0
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); cam.data.type='ORTHO'; cam.data.ortho_scale=S; cam.location=(0,-3,S/2-.006); cam.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(cam); sc.camera=cam
A,B='grass_medium_01_','grass_medium_02_'; g=lambda n,k,s=1,dry=0,e=.19:(n,int(k*2.2+.5),s,dry,e)
T=[a+'_LOD0' for a in(A+'tall_a',A+'tall_b',A+'tall_c')]
CELLS=[[g([B+'d',B+'b'],4),g([B+'a',B+'c'],5),g(T,4)],[g([B+'e'],2,1,0,.10),g([B+'b',B+'a'],6)],[g([A+'large_a_LOD0',A+'mid_a_LOD0',A+'mid_b_LOD0'],5,1.2),g(T,7,1.15)],[g(T,16,1.25),g([B+'b'],3),g(T,4,1.2,1)],
 [g(T,14,1.0,1),g([B+'a',B+'b'],6,.9,1)],[g([B+'d',B+'c'],3,1,1),g(T,8,1.2,1)],[g(['weed_plant_02_a_LOD0','weed_plant_02_b_LOD0','dandelion_01_a_LOD0','dandelion_01_c_LOD0'],4,1.5),g([B+'b',B+'a'],5)],[g([B+'e',B+'d'],3,.95),g(T,7,1.35,1)]]
atlas=np.zeros((PX*2,PX*4,4),'f4')
for i,c in enumerate(CELLS):
    for o in [o for o in bpy.data.objects if o.type=='MESH']: bpy.data.objects.remove(o)
    for names,k,s,dry,e in c:
        for j in range(k):
            n=R.choice(names); me=K[n].copy(); a=[q for q in G if n.startswith(q)][0]; me.materials.clear(); me.materials.append((D if dry else M)[a]); o=bpy.data.objects.new('g',me); o.location=(R.uniform(-e,e),R.uniform(-.12,.12),0); o.rotation_euler=(0,0,R.uniform(0,6.28)); q=s*R.uniform(.8,1.15); o.scale=(q,q,q*1.05); sc.collection.objects.link(o)
    sc.render.filepath=f'/tmp/gc{i}.png'; bpy.ops.render.render(write_still=True); atlas[(i//4)*PX:(i//4+1)*PX,(i%4)*PX:(i%4+1)*PX]=np.asarray(Image.open(f'/tmp/gc{i}.png').convert('RGBA'),'f4')
# цвет под прозрачным заливаем соседним, чтобы не было тёмной каймы
im=Image.fromarray(atlas.astype('u1')); c=atlas[...,:3].copy(); a=atlas[...,3:]/255; acc=c*a; wt=a.copy(); lay=[]; I=lambda x,s:np.dstack([np.asarray(Image.fromarray(x[...,k].astype('f4')).resize(s,2)) for k in range(x.shape[2])])
H,W=a.shape[:2]; fill=np.zeros_like(c); got=np.zeros((H,W,1),'f4')
for k in(1,2,4,8,16,32,64):
    p,q=I(acc,(W//k,H//k)),I(wt,(W//k,H//k)); p,q=I(p,(W,H)),I(q,(W,H)); m=(got<.5)&(q>.02); fill=np.where(m,p/np.maximum(q,1e-4),fill); got=np.where(m,1,got)
out=np.dstack([np.where(a>.98,c,fill),atlas[...,3]]); Image.fromarray(np.clip(out,0,255).astype('u1'),'RGBA').save(OUT,quality=88,alpha_quality=90,method=5,exact=True); bg=Image.new('RGB',(W,H),(120,130,140)); q=Image.open(OUT); bg.paste(q,(0,0),q); bg.save('/tmp/w/gc.jpg'); print(os.path.getsize(OUT)//1024)
