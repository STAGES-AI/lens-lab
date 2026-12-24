# Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
# SPDX-License-Identifier: GPL-3.0-or-later
"""A framing memory, scoped to a camera. Does not add drivers or handlers."""
import bpy
from .library import local_camera
from .optics import field
from .rigs import axial_focus

class LL_OT_Hold(bpy.types.Operator):
    bl_idname='lens_lab.hold'
    bl_label='Frame match'
    bl_description='Remember horizontal view or subject scale and solve for the focal length at the next mark'
    bl_options={'UNDO'}
    mode:bpy.props.EnumProperty(items=[('MARK','Memorize',''),('VIEW','Field',''),('SIZE','Subject','')])

    def execute(self,context):
        s=context.scene
        ob=s.camera
        deps=context.evaluated_depsgraph_get()
        ev=ob.evaluated_get(deps)
        w,h,dx,dy=field(ev.data,s)
        z=axial_focus(ev,deps)
        if self.mode=='MARK':
            ob['ll_hold']=[ev.data.lens/w,z,dx/w,dy/h,w/h]
            return {'FINISHED'}
        if 'll_hold' not in ob:
            return {'CANCELLED'}
        f,d,u,v,aspect=ob['ll_hold']
        if self.mode=='SIZE':
            if d<1e-6 or z<1e-6:
                self.report({'WARNING'},'Set a focus mark in front of the camera')
                return {'CANCELLED'}
            f*=z/d
        if abs(dx/w-u)+abs(dy/h-v)+abs(w/h-aspect)>.0001:
            self.report({'WARNING'},'Aspect or shift differs. Only horizontal scale is matched')
        local_camera(ob).lens=w*f
        return {'FINISHED'}


def draw(l,s):
    l.label(text='Store this view and focus mark')
    l.operator('lens_lab.hold',text='Remember framing',icon='VIEW_CAMERA').mode='MARK'
    if 'll_hold' in s.camera:
        row=l.row(align=True)
        row.operator('lens_lab.hold',text='Match field').mode='VIEW'
        row.operator('lens_lab.hold',text='Match scale').mode='SIZE'
        l.label(text='Scale uses current focus depth')
