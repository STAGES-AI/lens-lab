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
    zoom=family in ('AZ','PZ')
    count=2 if zoom else 4 if len(lenses)>6 else len(lenses)
    for i,mm in enumerate(lenses):
        if i%count==0:
            row=group.row(align=True)
        selected=c.get('ll_family')==family and abs(c.get('ll_mark',c.lens)-mm)<0.01
        label=f'{mm:g}' + (' mm' if len(lenses)==1 else '')
        if zoom:
            label+='–'+str(library.GLASS[family]['data'][i][3])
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


CLASSES=(LL_OT_Local,framing.LL_OT_Hold,nodes.LL_OT_Layer,film.LL_OT_Stock,film.LL_OT_Lut,effects.LL_OT_Fx,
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
