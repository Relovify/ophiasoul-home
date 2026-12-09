import bpy, sys, math
sc=bpy.context.scene; vl=bpy.context.view_layer
crease=float(sys.argv[-2]); out=sys.argv[-1]
hold=bpy.data.materials.new('HOLD'); hold.use_nodes=True
nt=hold.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); h=nt.nodes.new('ShaderNodeHoldout'); nt.links.new(h.outputs[0],o.inputs['Surface'])
vl.material_override=hold
for ob in []:
    if ob.type in ('MESH','CURVE'):
        if ob.type=='CURVE': ob.hide_render=True; continue
        for s in ob.material_slots: s.link='OBJECT'; s.material=hold
        if not ob.material_slots: ob.data.materials.append(hold)
sc.render.film_transparent=True
sc.cycles.samples=1
try: sc.cycles.use_denoising=False
except: pass
sc.render.use_freestyle=True; sc.render.line_thickness_mode='ABSOLUTE'; sc.render.line_thickness=1.2
fs=vl.freestyle_settings; fs.crease_angle=math.radians(crease); fs.use_culling=True
for ls in list(fs.linesets): fs.linesets.remove(ls)
ls=fs.linesets.new('surface'); ls.select_by_visibility=True; ls.visibility='VISIBLE'; ls.select_by_edge_types=True
ls.select_silhouette=True; ls.select_border=True; ls.select_crease=True; ls.select_contour=True
st=ls.linestyle; st.color=(1.0,1.0,1.0); st.thickness=1.2; st.alpha=1.0
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=out
bpy.ops.render.render(write_still=True); print('DONE')
