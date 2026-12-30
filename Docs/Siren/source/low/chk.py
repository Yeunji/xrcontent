import bpy,sys
w=sys.argv[1]
if w=='blend':
    bpy.ops.wm.open_mainfile(filepath='/home/user/siren2/blend/siren_stage_light.blend')
    for sc in bpy.data.scenes:
        print(sc.name,len(sc.objects),'polys',sum(len(o.data.polygons) for o in sc.objects if o.type=='MESH'),'anim',len(bpy.data.actions))
        for c in sc.collection.children: print('  ',c.name,[o.name for o in c.objects])
    print('imgs',[(i.name,bool(i.packed_file)) for i in bpy.data.images]); print('mats',[m.name for m in bpy.data.materials]); print('screens',len(bpy.data.screens))
    tot=0
    for o in bpy.data.scenes['Stage'].objects:
        if o.type=='MESH': n=sum(len(p.vertices)-2 for p in o.data.polygons); tot+=n; print(o.name,n,end=' | ')
    print('TRIS',tot)
    for sc in bpy.data.scenes: sc.render.filepath='/home/user/siren2/out/chkl_'+sc.name+'.png'; sc.render.film_transparent=False; bpy.ops.render.render(write_still=True,scene=sc.name)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='/home/user/siren2/blend/siren_stage_light.glb'); from mathutils import Vector; import math
    o=[o for o in bpy.data.objects if o.name.startswith('Ship_Hull')][0]; print('hull dims m',o.dimensions[:],o.matrix_world.median_scale)
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.transparent_max_bounces=40; sc.view_settings.view_transform='Standard'; W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
    c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); d=Vector((0,-.89,.454)); co.location=Vector((0,0,.08))+d*.88; c.lens=40; c.clip_start=.01; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.camera=co; sc.render.resolution_x,sc.render.resolution_y=1280,720; sc.render.filepath='/home/user/siren2/out/chkl_glb.png'; bpy.ops.render.render(write_still=True)
