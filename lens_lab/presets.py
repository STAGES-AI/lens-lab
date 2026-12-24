# Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
# SPDX-License-Identifier: GPL-3.0-or-later
"""Portable glass settings, deliberately independent of the camera's focus mark."""
import json
import math
from pathlib import Path
import bpy
from bpy_extras.io_utils import ExportHelper, ImportHelper
from bpy.props import StringProperty
from .optics import KITS
from .library import GATES

SCHEMA = 'lens-lab/preset/1'
ATTRS = ('lens','sensor_width','sensor_height')
IRIS = ('aperture_fstop','aperture_blades','aperture_rotation','aperture_ratio')


def pack(cam):
    return dict(credit='Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027',format=SCHEMA, family=cam.get('ll_family','CUSTOM'), squeeze=cam.get('ll_squeeze',1.0),
                mark=cam.get('ll_mark',cam.lens), gate=cam.get('ll_gate','KIT'),fit=cam.sensor_fit, use_dof=cam.dof.use_dof,
                glass={k:getattr(cam,k) for k in ATTRS},iris={k:getattr(cam.dof,k) for k in IRIS})


def unpack(ob,x):
    if not isinstance(x,dict) or x.get('format')!=SCHEMA:
        raise ValueError('Choose a Lens Lab lens preset')
    if x['family'] not in (*KITS, 'CUSTOM') or x['fit'] not in ('HORIZONTAL','VERTICAL','AUTO'):
        raise ValueError('Unknown lens family or film fit')
    if type(x['squeeze']) not in (float,int) or not 1<=x['squeeze']<=3 or type(x['use_dof'])!=bool:
        raise ValueError('Invalid squeeze or depth of field')
    for keys,values,obj in ((ATTRS,x['glass'],ob.data),(IRIS,x['iris'],ob.data.dof)):
        for k in keys:
            p=obj.bl_rna.properties[k]
            v=values[k]
            if type(v) not in (int,float) or not math.isfinite(v) or not p.hard_min<=v<=p.hard_max:
                raise ValueError('Invalid setting '+k)
            if k=='aperture_blades' and (type(v)!=int or v in (1,2)):
                raise ValueError('Invalid aperture blade count')
    mark=x.get('mark',x['glass']['lens'])
    gate=x.get('gate','KIT')
    if type(mark) not in (float,int) or not 0<mark<=1e6 or gate not in ('KIT',*GATES):
        raise ValueError('Invalid reference lens')
    if ob.data.users>1:
        ob.data=ob.data.copy()
    cam=ob.data
    cam['ll_mark']=float(mark)
    cam['ll_gate']=gate
    cam['ll_family']=x['family']
    cam['ll_squeeze']=x['squeeze']
    cam.sensor_fit=x['fit']
    cam.dof.use_dof=x['use_dof']
    for k in ATTRS:
        setattr(cam,k,x['glass'][k])
    for k in IRIS:
        setattr(cam.dof,k,x['iris'][k])


class LL_OT_Save(bpy.types.Operator, ExportHelper):
    bl_idname='lens_lab.save_glass'
    bl_label='Save glass'
    bl_description='Save a reusable lens preset. Focus, shifts, camera motion and scene finish stay with the shot'
    filename_ext='.lens.json'
    filter_glob: StringProperty(default='*.lens.json',options={'HIDDEN'})

    def invoke(self,context,event):
        self.filepath=bpy.path.clean_name(context.scene.camera.name)+self.filename_ext
        return ExportHelper.invoke(self,context,event)

    def execute(self,context):
        try:
            p=Path(bpy.path.abspath(self.filepath))
            p.write_text(json.dumps(pack(context.scene.camera.data),indent=2,ensure_ascii=False,allow_nan=False),encoding='utf8')
        except (OSError,ValueError) as exc:
            self.report({'ERROR'},str(exc))
            return {'CANCELLED'}
        return {'FINISHED'}


class LL_OT_Load(bpy.types.Operator, ImportHelper):
    bl_idname='lens_lab.load_glass'
    bl_label='Load glass'
    bl_description='Load a saved lens while keeping the shot’s focus mark, shift and camera movement'
    bl_options={'UNDO'}
    filename_ext='.lens.json'
    filter_glob: StringProperty(default='*.lens.json',options={'HIDDEN'})

    def execute(self,context):
        try:
            x=json.loads(Path(bpy.path.abspath(self.filepath)).read_text(encoding='utf8'))
            unpack(context.scene.camera,x)
        except (OSError,KeyError,TypeError,ValueError,OverflowError) as exc:
            self.report({'ERROR'},str(exc))
            return {'CANCELLED'}
        if x['family'] in KITS:
            context.scene.ll_family=x['family']
        return {'FINISHED'}
