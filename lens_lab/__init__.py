# Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
# SPDX-License-Identifier: GPL-3.0-or-later
"""Lens Lab, a scene-camera desk in the native 3D View sidebar."""
import bpy
from bpy.props import EnumProperty
from bpy.types import Panel, Operator
from . import rigs, optics, bridge, presets, library, nodes, film, effects, framing

class LL_OT_View(Operator):
    bl_idname = 'lens_lab.view'
    bl_label = 'Camera view'
    bl_description = 'Look through the scene camera in this viewport or return to the prior view'

    def execute(self, context):
        space=context.space_data
        if space.use_local_camera and space.camera != context.scene.camera:
            space.camera = context.scene.camera
            if space.region_3d.view_perspective == 'CAMERA':
                return {'FINISHED'}
        window_region=next(r for r in context.area.regions if r.type=='WINDOW')
        with context.temp_override(region=window_region):
            bpy.ops.view3d.view_camera()
        return {'FINISHED'}


class LL_OT_Local(Operator):
    bl_idname='lens_lab.make_local'
    bl_label='Make settings independent'
    bl_description='Keep direct slider edits on this camera or on this scene finish'
    bl_options={'UNDO'}
    part: EnumProperty(items=[('CAMERA','Camera data',''),('FINISH','Scene compositor','')])

    def execute(self,context):
        scene=context.scene
        if self.part=='CAMERA':
            if not scene.camera or not scene.camera.is_editable:
                self.report({'WARNING'},'Select an editable camera or create a new rig')
                return {'CANCELLED'}
            rigs.local_action(library.local_camera(scene.camera))
        else:
            optics.local_tree(scene)
        return {'FINISHED'}


def movement_buttons(layout):
    row = layout.row(align=True)
    for key,label,_ in rigs.RIGS:
        row.operator('lens_lab.add_rig',text=label).kind=key


def panel(layout, ident, title, icon, closed=False):
    h,b=layout.panel('ll_'+ident,default_closed=closed)
    h.label(text=title,icon=icon)
    return b


def draw_lens(l,s,c,family):
    a,b=optics.angles(c,s)
    d=c.dof
    active=optics.KITS.get(c.get('ll_family'),('Custom',))[0]
    col=l.column(align=True)
    col.label(text=active,icon='CAMERA_DATA')
    row=col.row()
    row.label(text=f'{c.lens:g} mm  /  f{d.aperture_fstop:.1f}' if d.use_dof else f'{c.lens:g} mm  /  Deep')
    sub=row.row()
    sub.alignment='RIGHT'
    sub.label(text=f'{s.render.fps/s.render.fps_base:.3f}'.rstrip('0').rstrip('.')+' fps')
    col.label(text=f'{a:.1f}° horizontal    {b:.1f}° vertical')
    l.separator(factor=0.35)
    group=l.column(align=True)
    group.prop(s,'ll_family',text='Kit')
    lenses=optics.FOCALS[family]
    marks=library.GLASS[family]['data'] if family in library.GLASS else []
    zoom=any(len(mark)>3 for mark in marks)
    count=2 if zoom else 4 if len(lenses)>6 else len(lenses)
    for i,mm in enumerate(lenses):
        if i%count==0:
            row=group.row(align=True)
        selected=c.get('ll_family')==family and abs(c.get('ll_mark',c.lens)-mm)<0.01
        label=f'{mm:g}' + (' mm' if len(lenses)==1 else '')
        if zoom and len(marks[i])>3:
            label+=f'–{marks[i][3]:g}'
        op=row.operator('lens_lab.lens',text=label,depress=selected)
        op.family=family
        op.mm=mm
    library.draw_reference(l,s,c)
    if c.get('ll_family')=='SCOPE' or c.get('ll_family') in library.GLASS and library.GLASS[c['ll_family']]['squeeze']>1:
        row=l.row(align=True)
        for ratio in (1.0,1.33,1.5,1.6,1.8,2.0):
            row.operator('lens_lab.squeeze',text=f'{ratio:g}×',depress=abs(c.get('ll_squeeze',1)-ratio)<0.001).ratio=ratio
        l.label(text='Desqueezed  •  '+f"{c.sensor_width/c.get('ll_squeeze',1):.1f} mm physical gate")
    col=l.column(align=True)
    col.prop(c,'lens',text='Focal length')
    col.prop(c,'sensor_width',text='Effective gate' if c.get('ll_squeeze',1)>1 else 'Sensor width')
    if c.sensor_fit=='VERTICAL':
        col.prop(c,'sensor_height',text='Sensor height')
    row=col.row(align=True)
    row.prop(c,'shift_x',text='Shift X')
    row.prop(c,'shift_y',text='Y')
    if family=='EDGE':
        l.label(text='Finish in Edge falloff below',icon='INFO')


def draw_iris(l,cam):
    d=cam.data.dof
    l.prop(d,'use_dof',text='Depth of field')
    col=l.column(align=True)
    col.prop(d,'focus_object',text='Target')
    if d.focus_object and d.focus_object.type=='ARMATURE':
        col.prop_search(d,'focus_subtarget',d.focus_object.data,'bones',text='Bone')
    if not d.focus_object:
        col.prop(d,'focus_distance',text='Focus')
    row=col.row(align=True)
    row.prop(d,'aperture_fstop',text='F-stop')
    row.prop(d,'aperture_blades',text='Blades')
    row=col.row(align=True)
    row.prop(d,'aperture_ratio',text='Ratio')
    row.prop(d,'aperture_rotation',text='Angle')
    row=l.row(align=True)
    row.operator('lens_lab.target',text='Release' if d.focus_object else 'Mark focus',icon='PIVOT_CURSOR')
    row.operator('lens_lab.key',text='Key lens',icon='KEY_HLT').mode='LENS'


def draw_rig(l,cam):
    movement_buttons(l)
    r=rigs.get_rig(cam)
    if not r:
        l.label(text='New rig at current pose',icon='INFO')
        return
    kind,anchor,base,head=r
    l.label(text=kind.title()+'  /  Movement', icon='EMPTY_ARROWS')
    col=l.column(align=True)
    if kind=='DOLLY':
        col.prop(base,'location',index=2,text='Travel Z')
        row=col.row(align=True)
        row.prop(base,'location',index=0,text='Truck')
        row.prop(base,'location',index=1,text='Lift')
    elif kind=='ORBIT':
        col.prop(head,'location',index=2,text='Radius')
        row=col.row(align=True)
        row.prop(base,'rotation_euler',index=1,text='Arc')
        row.prop(base,'rotation_euler',index=0,text='Rise')
    else:
        col.prop(head,'location',index=0,text='Boom length')
        row=col.row(align=True)
        row.prop(base,'rotation_euler',index=2,text='Swing')
        row.prop(base,'rotation_euler',index=1,text='Boom')
    row=l.row(align=True)
    for i,title in ((1,'Pan'),(0,'Tilt'),(2,'Roll')):
        row.prop(head,'rotation_euler',index=i,text=title)
    row=l.row(align=True)
    row.operator('lens_lab.key',text='Key move',icon='KEY_HLT').mode='RIG'
    if cam.get('ll_previous'):
        row.operator('lens_lab.previous',text='Source',icon='LOOP_BACK')


def draw_edge(l,s):
    n=optics.edge(s)
    l.label(text='Scene-wide  •  Compositor')
    l.operator('lens_lab.edge',text=('Enable falloff' if n.mute else 'Bypass falloff') if n else 'Add edge falloff',
               icon='NODE_COMPOSITING',depress=bool(n and not n.mute))
    if n:
        col=l.column(align=True)
        for sock in n.inputs:
            if sock.type=='VALUE' and not sock.is_linked:
                col.prop(sock,'default_value',text=sock.name,slider=True)
        if not s.render.use_compositing:
            l.prop(s.render,'use_compositing',text='Enable compositing')
        if not n.outputs[0].is_linked:
            l.label(text='Group is disconnected',icon='ERROR')


def catalog():
    """Stable keys for search, independent of display order."""
    rows = {}
    for key, gate in library.GATES.items():
        rows['G_'+key] = ('Camera  /  '+gate[0], 'Sensor', key, None)
    for key, lengths in optics.FOCALS.items():
        for i, mm in enumerate(lengths):
            focal = f'{mm:g}'
            if key in library.GLASS:
                data = library.GLASS[key]['data'][i]
                if len(data)>3:
                    focal += f'–{data[3]:g}'
            label = f'Lens  /  {optics.KITS[key][0]}  /  {focal} mm'
            rows[f'L_{key}_{mm:g}'] = (label, 'Glass', key, mm)
    for family, entries in film.ITEMS.items():
        for key, name, *_ in entries:
            rows['F_'+key] = (f'{family}  /  {name}', 'Film', family, key)
    return rows


CATALOG = catalog()


class LL_OT_Find(Operator):
    bl_idname = 'lens_lab.find'
    bl_label = 'Find camera, lens or film'
    bl_description = 'Search the whole catalog and apply the selected gate, lens, stock, print or study'
    bl_property = 'entry'
    bl_options = {'UNDO'}
    entry: EnumProperty(items=[(key, row[0], 'Apply '+row[0]) for key,row in CATALOG.items()])

    @classmethod
    def poll(cls, context):
        cam = context.scene.camera if context.scene else None
        return bool(cam and cam.type == 'CAMERA' and cam.data.type == 'PERSP')

    def invoke(self, context, event):
        context.window_manager.invoke_search_popup(self)
        return {'RUNNING_MODAL'}

    def execute(self, context):
        if not self.properties.is_property_set('entry'):
            return {'CANCELLED'}
        _, kind, group, val = CATALOG[self.entry]
        scene = context.scene
        if kind == 'Glass':
            result = bpy.ops.lens_lab.lens(family=group, mm=val)
            if 'FINISHED' in result:
                scene.ll_family = group
            return result
        if kind == 'Sensor':
            scene.ll_gate = group
            return bpy.ops.lens_lab.set_gate()
        previous = scene.ll_stock_family, scene.ll_stock
        scene.ll_stock_family = group
        scene.ll_stock = val
        success = False
        try:
            result = bpy.ops.lens_lab.stock()
            success = 'FINISHED' in result
            return result
        finally:
            if not success:
                scene.ll_stock_family, scene.ll_stock = previous


class LL_PT_Desk(Panel):
    bl_idname='LL_PT_desk'
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='Lens Lab'
    bl_label='STAGES Lens Lab'
    bl_order=0

    def draw(self, context):
        l=self.layout
        l.use_property_decorate=False
        s=context.scene
        ob=s.camera
        row=l.row(align=True)
        row.prop(s,'camera',text='')
        if ob and ob.type=='CAMERA':
            row.operator('lens_lab.view',icon='VIEW_CAMERA',text='')
        else:
            l.label(text='Create a camera rig')
            movement_buttons(l)
            return
        if ob.data.type!='PERSP':
            l.label(text='Create a perspective rig',icon='INFO')
            movement_buttons(l)
            return
        if context.space_data.use_local_camera and context.space_data.camera!=ob:
            l.label(text='View uses another camera',icon='INFO')
        if ob.data.library or ob.data.users>1+int(ob.data.use_fake_user):
            l.label(text='Linked lens controls',icon='INFO')
            l.operator('lens_lab.make_local',text='Separate camera data',icon='UNLINKED').part='CAMERA'
        if optics.shared_tree(s.compositing_node_group):
            l.label(text='Shared finish controls',icon='INFO')
            l.operator('lens_lab.make_local',text='Separate scene finish',icon='UNLINKED').part='FINISH'
        l.operator('lens_lab.find', text='Find camera, lens or film', icon='VIEWZOOM')
        draw_lens(l,s,ob.data,s.ll_family)
        b=panel(l,'gate','Format & sources','CAMERA_DATA',True)
        if b: library.draw_gate(b,s,ob.data)
        b=panel(l,'iris','Focus & iris','PIVOT_CURSOR')
        if b: draw_iris(b,ob)
        b=panel(l,'move','Camera rig','EMPTY_AXIS')
        if b: draw_rig(b,ob)
        b=panel(l,'match','Framing memory','VIEW_CAMERA',True)
        if b: framing.draw(b,s)
        b=panel(l,'film','Film stocks & print','FILE_MOVIE',True)
        if b: film.draw(b,s)
        b=panel(l,'effects','Optical effects','SHADING_RENDERED',True)
        if b: effects.draw(b,s)
        b=panel(l,'finish','Edge falloff','NODE_COMPOSITING',True)
        if b: draw_edge(b,s)
        b=panel(l,'timing','Shutter','TIME',True)
        if b:
            b.prop(s.render,'use_motion_blur',text='Scene motion blur')
            b.prop(s.render,'motion_blur_shutter',text='Frames')
            b.prop(s.render,'motion_blur_position',text='Timing')
            b.label(text=f'{360*s.render.motion_blur_shutter:.1f}°   /   {1000*s.render.motion_blur_shutter*s.render.fps_base/s.render.fps:.2f} ms')
        b=panel(l,'save','Lens presets','PRESET',True)
        if b:
            row=b.row(align=True)
            row.operator('lens_lab.save_glass',text='Save',icon='FILE_TICK')
            row.operator('lens_lab.load_glass',text='Load',icon='FILE_FOLDER')
        b=panel(l,'send','Handoff','EXPORT')
        if b:
            b.label(text='USD  /  After Effects  /  JSON')
            b.operator('lens_lab.export',text='Export camera package',icon='EXPORT')
        b=panel(l,'credits','About STAGES Lens Lab','INFO',True)
        if b:
            b.label(text='Authored and designed by')
            b.label(text='Dustin Hollywood')
            b.label(text='NAKID™ PICTURES, LLC')
            b.label(text='and STAGES AI, LLC  ·  © 2027')
            b.label(text='GPL 3.0 or later')
            b.label(text='Independent simulations')


CLASSES=(LL_OT_Find,LL_OT_Local,framing.LL_OT_Hold,nodes.LL_OT_Layer,film.LL_OT_Stock,film.LL_OT_Lut,effects.LL_OT_Fx,
         rigs.LL_OT_Rig,rigs.LL_OT_Previous,rigs.LL_OT_Target,rigs.LL_OT_Key,
         optics.LL_OT_Lens,optics.LL_OT_Squeeze,optics.LL_OT_Edge,bridge.LL_OT_Export,
         library.LL_OT_Gate,presets.LL_OT_Save,presets.LL_OT_Load,LL_OT_View,LL_PT_Desk)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.Scene.ll_stock=EnumProperty(name='Film profile',items=film.items)
    bpy.types.Scene.ll_stock_family=EnumProperty(name='Film family',items=film.CATEGORIES,update=film.switch)
    bpy.types.Scene.ll_fx=EnumProperty(name='Effect',items=effects.items)
    bpy.types.Scene.ll_fx_family=EnumProperty(name='Optical family',items=effects.CATEGORIES,update=effects.switch)
    bpy.types.Scene.ll_gate=EnumProperty(name='Sensor',items=library.GATE_ITEMS,default='KIT')
    bpy.types.Scene.ll_family=EnumProperty(name='Lens kit',items=optics.FAMILIES,default='SPHERE',
                                          description='Browse a family, then click a focal length to mount the lens')


def unregister():
    del bpy.types.Scene.ll_stock
    del bpy.types.Scene.ll_stock_family
    del bpy.types.Scene.ll_fx
    del bpy.types.Scene.ll_fx_family
    del bpy.types.Scene.ll_gate
    del bpy.types.Scene.ll_family
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
