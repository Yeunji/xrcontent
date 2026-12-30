
import bpy,sys
f,out=sys.argv[1:]; bpy.ops.wm.open_mainfile(filepath=f); sc=bpy.data.scenes['Siren_BasePose']
m=bpy.data.materials.new('wire'); m.use_nodes=True; n=m.node_tree.nodes; n.clear(); e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(.01,.02,.03,1); o_=n.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0],o_.inputs[0])
q=t=0
for o in list(sc.objects):
    if o.type!='MESH': continue
    q+=sum(len(p.vertices)==4 for p in o.data.polygons); t+=sum(len(p.vertices)-2 for p in o.data.polygons); tot=len(o.data.polygons)
    o.modifiers.clear(); d=o.copy(); d.data=o.data.copy(); sc.collection.objects.link(d); d.data.materials.clear(); d.data.materials.append(m); d.data.polygons.foreach_set('material_index',[0]*len(d.data.polygons)); w=d.modifiers.new('w','WIREFRAME'); w.thickness=.012; w.offset=0; w.use_even_offset=False; w.use_boundary=True
print('SIREN tris',t,'quads',q,'faces',sum(len(o.data.polygons) for o in sc.objects if o.type=='MESH' and not o.modifiers))
sc.render.film_transparent=False; sc.render.filepath=out; bpy.ops.render.render(write_still=True,scene=sc.name)
