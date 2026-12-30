import sys; sys.argv=['x']
exec(open('/home/user/siren2/low/stage.py').read())
import re, os
from collections import OrderedDict
OUT='/home/user/siren2/blend/'; os.makedirs(OUT,exist_ok=True)
def key(o): return o.name.split('.')[0]
def bake(o):
    """world-space copy of the mesh, returns outline thickness in world units"""
    bpy.context.view_layer.update(); M=o.matrix_world.copy(); s=M.median_scale; o.data.transform(M); o.parent=None; o.matrix_world=Matrix.Identity(4)
    t=[m.thickness*s for m in o.modifiers if m.type=='SOLIDIFY']; o.modifiers.clear(); return t[0] if t else 0
def join(objs,name,coll,root,ol=True):
    th=[bake(o) for o in objs]; th=[t for t in th if t]
    if len(objs)>1:
        if any(o.data.uv_layers for o in objs):
            for o in objs:
                if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
                o.data.uv_layers[0].name='UVMap'
        with bpy.context.temp_override(active_object=objs[0],selected_editable_objects=objs,selected_objects=objs): bpy.ops.object.join()
    o=objs[0]; o.name=name; o.data.name=name; me=o.data
    # tidy material slots : one slot per material, outline last
    idx=np.zeros(len(me.polygons),int); me.polygons.foreach_get('material_index',idx); mats=list(me.materials); used=[]
    for i in np.unique(idx):
        if mats[i] not in used: used.append(mats[i])
    new=np.array([used.index(mats[i]) if i in idx else 0 for i in range(len(mats))])[idx]; me.materials.clear()
    for m in used: me.materials.append(m)
    me.polygons.foreach_set('material_index',new)
    import bmesh
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bmesh.ops.dissolve_degenerate(bm,edges=bm.edges,dist=1e-4); bm.to_mesh(me); bm.free()
    if th and ol:
        me.materials.append(outline()); s=o.modifiers.new('Outline','SOLIDIFY'); s.thickness=float(np.median(th)); s.offset=1; s.use_flip_normals=True; s.use_rim=False; s.material_offset=len(me.materials)
    for c in list(o.users_collection): c.objects.unlink(o)
    coll.objects.link(o); me.transform(Matrix.Translation(-root.location)); o.parent=root; return o
def coll(sc,name):
    c=bpy.data.collections.new(name); sc.collection.children.link(c); return c
def empty(name,loc,c,size=2):
    e=bpy.data.objects.new(name,None); e.location=loc; e.empty_display_size=size; e.empty_display_type='PLAIN_AXES'; c.objects.link(e); bpy.context.view_layer.update(); return e
def sirenparts(objs,c,root):
    P=OrderedDict(Body=('body','neck','head','ear','arm','shoulder','palm','finger','thumb'),Hair=('haircap','lock'),Tail=('tail',),Fins=('fin',),Jewelry=('collar','armhole','cuff','belt'),Crown=('crown','crown2','coral','bead','twig','wheel','spoke','hub'))
    left=list(objs)
    for n,k in P.items():
        g=[o for o in left if key(o) in k]; left=[o for o in left if o not in g]; join(g,'Siren_'+n,c,root)
    assert not left,[o.name for o in left]
sc=bpy.context.scene
WTH=-48
reset(); sc=bpy.context.scene; sc.name='Stage'
table(); a0=len(OBJ); realcup(); a1=len(OBJ); water(th=WTH); a2=len(OBJ); top=bigrock(True); a3=len(OBJ); boat(WTH); a4=len(OBJ); seat(top,toward(WTH),{-1:OP,1:OP},'sing',(-8,0,0))
G=dict(table=OBJ[:a0],real=OBJ[a0:a1],water=OBJ[a1:a2],rock=OBJ[a2:a3],ship=OBJ[a3:a4],siren=OBJ[a4:])
olds=[o for o in bpy.data.objects if o.type=='EMPTY']
cS,cB,cR,cW,cC,cT=[coll(sc,n) for n in('1 세이렌','2 배와 선원','3 바위와 커피','4 바다와 파도','5 실물 컵 (참고용)','6 탁자 (참고용)')]
# siren
s=G['siren']; stone=[o for o in s if key(o)=='rock']; r=empty('Siren',(ROCK[0],ROCK[1],top+.3),cS); sirenparts([o for o in s if key(o)!='rock'],cS,r)
# ship
a=math.radians(WTH); r=empty('Ship',(RP*math.cos(a),RP*math.sin(a),WZ),cB,4); S=G['ship']; men=[];cur=None; body=[]
for o in S:
    k=key(o)
    if k=='mb': cur=[]; men.append(cur)
    (cur if cur is not None and (k[0]=='m' and k!='mast' or k in('rope','wax')) else body).append(o)
    if k in('mast','yard','furl'): cur=None
names=[(key(o),o) for o in body]; hu=[o for k,o in names if k in('hull','rail','stem','stern')]; oa=[o for k,o in names if k=='oar']; rest=[o for k,o in names if k in('mast','yard','furl')]; assert len(hu)+len(oa)+len(rest)==len(body)
join(hu,'Ship_Hull',cB,r); join(oa,'Ship_Oars',cB,r); join(rest,'Ship_MastSail',cB,r)
for i,m in enumerate(men): join(m,('Sailor_%02d'%(i+1)) ,cB,r)
print('men',len(men),[len(m) for m in men])
# rock + coffee
r=empty('Rock',(ROCK[0],ROCK[1],0),cR,4); R=G['rock']; ro=[o for o in R if key(o)=='rock']; foam=[o for o in R if key(o)=='foam']; cups=[o for o in R if key(o) in('cup','sleeve','lid')]; assert len(cups)==9
for i,o in enumerate(ro): join([o],'Rock_%d'%(i+1),cR,r)
for i in range(len(ro)):   # flat base : nothing may show below the real tabletop
    o=bpy.data.objects['Rock_%d'%(i+1)]; import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,.02),plane_no=(0,0,1),clear_inner=True); bm.to_mesh(o.data); bm.free()
join(stone,'Rock_Seat',cR,r)
for i in range(3): join(cups[3*i:3*i+3],'Coffee_%d'%(i+1),cR,r)
r=empty('Sea',(0,0,0),cW,4); join(foam,'Foam_Rock',cW,r)
W=G['water']; wv=[o for o in W if key(o)=='wave']; wf=[o for o in W if key(o)=='foam']; print('waves',len(wv),len(wf))
join([o for o in W if key(o)=='water'],'Water',cW,r); join([o for o in W if key(o)=='stroke'],'Water_Lines',cW,r)
for i,(o,f) in enumerate(zip(wv,wf)): join([o],'Wave_%d'%(i+1),cW,r); join([f],'Wave_%d_Foam'%(i+1),cW,r)
r=empty('RealCup',(0,0,0),cC,4); join(G['real'],'RealCup_Mesh',cC,r); r=empty('Table',(0,0,0),cT,4); T=G['table']
for o in T: join([o],'Table_'+('Top' if key(o)=='table' else 'Edge'),cT,r)
for e in olds: bpy.data.objects.remove(e)
for c in (cC,cT):   # real cup and table are not AR models
    for o in list(c.objects): bpy.data.objects.remove(o)
    bpy.data.collections.remove(c)
def finish(sc,tgt,az,el,dist,res):
    sc.unit_settings.system='METRIC'; sc.unit_settings.scale_length=.01; sc.unit_settings.length_unit='CENTIMETERS'
    a_,e_=math.radians(az),math.radians(el); d=Vector((math.sin(a_)*math.cos(e_),-math.cos(a_)*math.cos(e_),math.sin(e_)))
    c=bpy.data.cameras.new(sc.name+'_Camera'); c.lens=40; c.clip_end=2000; co=bpy.data.objects.new(c.name,c); sc.collection.objects.link(co); co.location=Vector(tgt)+d*dist; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.camera=co
    l=bpy.data.lights.new(sc.name+'_Sun','SUN'); l.energy=1.9; l.angle=.35; lo=bpy.data.objects.new(l.name,l); sc.collection.objects.link(lo); right=Vector(tuple(np.cross(-A(d),A([0,0,1])))); lo.rotation_euler=(d+Vector((0,0,.9))-right*.7).to_track_quat('Z','Y').to_euler(); lo.location=(0,0,60)
    sc.render.resolution_x,sc.render.resolution_y=res
bpy.context.view_layer.update(); print('LOW',[(o.name,round(min((o.matrix_world@v.co).z for v in o.data.vertices),2)) for o in sc.objects if o.type=='MESH' and min((o.matrix_world@v.co).z for v in o.data.vertices)<0])
finish(sc,(0,0,8),0,27,88,(1280,720))
# second scene : siren alone in a straight pose
s2=bpy.data.scenes.new('Siren_BasePose'); s2.world=sc.world; s2.render.engine=sc.render.engine; s2.cycles.samples=sc.cycles.samples; s2.render.film_transparent=sc.render.film_transparent; s2.view_settings.view_transform=sc.view_settings.view_transform
for at in('use_denoising','device'): 
    try: setattr(s2.cycles,at,getattr(sc.cycles,at))
    except Exception as ex: print(ex)
bpy.context.window.scene=s2; OBJ.clear(); siren(); bpy.context.view_layer.update(); i=0; group(0,(0,0,0),K,0)
c2=coll(s2,'세이렌 기본 자세'); r=empty('Siren_Base',(0,0,0),c2); es=[o for o in s2.collection.objects if o.type=='EMPTY']
n=len(bpy.data.objects); parts=list(OBJ); sirenparts(parts,c2,r)
for o in c2.objects: o.name=o.name.split('.')[0].replace('Siren_','Base_') if o.type=='MESH' else o.name
for e in es: bpy.data.objects.remove(e)
zs=[v.co.z for o in c2.objects if o.type=='MESH' for v in o.data.vertices]; print('siren z',min(zs),max(zs)); finish(s2,(0,0,(min(zs)+max(zs))/2),0,4,7.5,(900,1100))
bpy.context.window.scene=sc
# material names and solid-view colours
NM={'vca':'Water_VertexColor','outline':'Outline','wood':'Wood','skin':'Skin','rock':'Rock','gold':'Gold','hair1':'Hair_Dark','hair2':'Hair_Light'}
for m in list(bpy.data.materials):
    if not m.users: bpy.data.materials.remove(m); continue
    m.name=NM.get(m.name,m.name)
    if m.node_tree and 'Principled BSDF' in m.node_tree.nodes: m.diffuse_color=m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value
for n_,c_ in(('tex_scale',(.02,.2,.12,1)),('tex_finT',(.05,.45,.4,1)),('Water_VertexColor',(.2,.6,.68,1)),('Outline',(.05,.02,.01,1))):
    if n_ in bpy.data.materials: bpy.data.materials[n_].diffuse_color=c_
for m in bpy.data.materials:
    if m.name.startswith('tex_face'): m.diffuse_color=bpy.data.materials['Skin'].diffuse_color
print('screens',len(bpy.data.screens))
for scr in bpy.data.screens:
    for ar in scr.areas:
        if ar.type=='VIEW_3D':
            for sp in ar.spaces:
                if sp.type=='VIEW_3D': sp.shading.type='MATERIAL'; sp.clip_end=2000; sp.region_3d.view_perspective='CAMERA'
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all(); bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=OUT+'siren_stage_light.blend',compress=True)
# glb, metres
root=bpy.data.objects.new('SirenStage',None); sc.collection.objects.link(root); root.scale=(.01,)*3
for o in sc.objects:
    if o.type=='EMPTY' and o is not root and o.parent is None: o.parent=root
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=OUT+'siren_stage_light.glb',use_active_scene=True,export_apply=False,export_animations=False,export_cameras=False,export_lights=False)
