# Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
# SPDX-License-Identifier: GPL-3.0-or-later
"""Camera-only interchange. No dependencies outside Blender, no external services."""
import json
import math
import re
from pathlib import Path

import bpy
from bpy_extras.io_utils import ExportHelper
from bpy.props import BoolProperty, EnumProperty, StringProperty
from mathutils import Matrix
from .nodes import describe
from .library import reference, gate_ref
from .optics import field, edge, KITS
from .rigs import axial_focus

TO_Y_UP = Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))


def edge_values(scene):
    n = edge(scene)
    if not n:
        return None
    return dict(scene_compositing=bool(scene.render.use_compositing), bypass=bool(n.mute),
                linked_to_output=any(l.to_node.type=='GROUP_OUTPUT' and l.to_node.is_active_output
                                     for l in n.outputs[0].links),
                inputs={i.name:(None if i.is_linked else i.default_value)
                        for i in n.inputs if i.type=='VALUE'})


def sample(s, obj, deps, frame, previous, settings):
    ev = obj.evaluated_get(deps)
    d = ev.data
    if d.type != 'PERSP':
        raise ValueError('Only perspective cameras have a pinhole lens model here')
    width,height,xshift,yshift = field(d,s)
    m = ev.matrix_world
    unit = s.unit_settings.scale_length
    # Blender scales a camera icon without scaling the frustum.
    rot = m.to_quaternion().to_matrix().to_4x4()
    rot.translation = m.translation * unit
    dof = d.dof
    focus = axial_focus(ev, deps) * unit
    f = d.lens
    r = s.render
    span = float(r.motion_blur_shutter) if r.use_motion_blur else 0.0
    opening = {'START':0.0,'CENTER':-0.5,'END':-1.0}[r.motion_blur_position] * span
    pose = TO_Y_UP @ rot
    st = dict(frame=frame, world_m=[list(row) for row in rot],
              focal_mm=f, sensor_fit=d.sensor_fit, sensor_mm=[d.sensor_width,d.sensor_height],
              aperture_mm=[width,height], offset_mm=[xshift,yshift],
              shift=[d.shift_x,d.shift_y], focus_m=focus,
              focus_object=dof.focus_object.name if dof.focus_object else None,
              dof=dof.use_dof, f_stop=dof.aperture_fstop, blades=dof.aperture_blades,
              blade_angle_deg=math.degrees(dof.aperture_rotation), bokeh_ratio=dof.aperture_ratio,
              clip_m=[d.clip_start*unit,d.clip_end*unit],
              family=KITS.get(d.get('ll_family'),('Custom',))[0],
              squeeze=d.get('ll_squeeze',1.0), shutter_frames=[opening,opening+span],
              edge_finish=edge_values(s),finish_layers=describe(s))
    # Column-vector Blender world to AE's X right, Y down, Z forward.
    angles = rot.to_euler('ZYX',previous) if previous is not None else rot.to_euler('ZYX')
    px,py,pz = rot.translation
    w,h=settings['resolution']
    zoom = f*w*settings['pixel_aspect']/width
    ae=[(frame-settings['start'])/settings['fps'], [w/2+100*px,h/2-100*pz,100*py],
        math.degrees(angles.x)-90, -math.degrees(angles.y), -math.degrees(angles.z),
        zoom, 100*focus, zoom/dof.aperture_fstop, int(dof.use_dof), dof.aperture_ratio]
    usd=dict(transform=tuple(tuple(row) for row in pose.transposed()),
             focalLength=f/100, horizontalAperture=width/100, verticalAperture=height/100,
             horizontalApertureOffset=xshift/100, verticalApertureOffset=yshift/100,
             focusDistance=focus, fStop=dof.aperture_fstop if dof.use_dof else 0,
             clippingRange=tuple(st['clip_m']), shutter_open=opening, shutter_close=opening+span)
    return st,usd,ae,angles


def gather(context, preview=False, samples=1):
    s=context.scene
    r=s.render
    ob=s.camera
    if not ob or ob.type != 'CAMERA':
        raise ValueError('Select a scene camera first')
    first,last=(s.frame_preview_start,s.frame_preview_end) if preview else (s.frame_start,s.frame_end)
    original = (s.frame_current,s.frame_subframe)
    res = [int(k*r.resolution_percentage//100) for k in (r.resolution_x,r.resolution_y)]
    cfg = dict(credit='Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027',format='lens-lab/1', camera=ob.name, start=first, end=last, samples_per_frame=samples,
               fps=r.fps/r.fps_base, fps_numerator=r.fps, fps_base=r.fps_base, resolution=res,
               pixel_aspect=r.pixel_aspect_x/r.pixel_aspect_y,
               lens_reference=reference(ob.data), sensor_reference=gate_ref(ob.data),
               z_up_world='Right handed XYZ, camera looks along local -Z, up +Y. Row storage, column vectors, translations in meters.',
               ae='100 px per meter, comp center origin, rotation XYZ channels. First sample is comp time zero.',
               usd='Y up, meters, /Camera, original source frame numbers. Projection is already desqueezed.',
               finish='Values describe the Blender scene. No post effect is added by the camera importers.',
               color=dict(display=s.display_settings.display_device, view=s.view_settings.view_transform,
                          look=s.view_settings.look, exposure=s.view_settings.exposure, gamma=s.view_settings.gamma))
    issues=[]
    if any(m.camera for m in s.timeline_markers):
        issues.append('Single camera only. Cut markers do not switch the exported camera.')
    if r.use_border:
        issues.append('Render border is excluded. The optical gate covers the entire frame.')
    if abs(cfg['pixel_aspect']-1)>1e-6:
        issues.append('Check non-square pixel interpretation in After Effects.')
    previous=None
    rows,usd,ae=[],[],[]
    try:
        for i in range((last-first)*samples+1):
            whole,part = divmod(i,samples)
            frame=first+whole
            s.frame_set(frame,subframe=part/samples)
            st,u,a,previous=sample(s,ob,context.evaluated_depsgraph_get(),frame+part/samples,previous,cfg)
            rows.append(st)
            usd.append(u)
            ae.append(a)
    finally:
        s.frame_set(original[0],subframe=original[1])
        if s.camera != ob:
            s.camera = ob
    if any(abs(x)>1e-5 for row in rows for x in row['offset_mm']):
        issues.append('Off-axis shift is preserved in USD and JSON. The AE camera is centered.')
    cfg['warnings']=issues
    cfg['frames']=rows
    return cfg,usd,ae


def usda(cfg,data):
    lines=['#usda 1.0','# '+cfg['credit'],'(', '    defaultPrim = "Camera"', '    upAxis = "Y"', '    metersPerUnit = 1',
           '    startTimeCode = '+str(cfg['start']), '    endTimeCode = '+str(cfg['end']),
           '    timeCodesPerSecond = '+str(cfg['fps']), '    framesPerSecond = '+str(cfg['fps']),
           ')','','def Camera "Camera"', '{','    uniform token[] xformOpOrder = ["xformOp:transform"]',
           '    token projection = "perspective"']
    for k in data[0]:
        kind = {'transform':'matrix4d','clippingRange':'float2','shutter_open':'double','shutter_close':'double'}.get(k,'float')
        name = {'transform':'xformOp:transform','shutter_open':'shutter:open','shutter_close':'shutter:close'}.get(k,k)
        lines.append('    '+kind+' '+name+' = '+str(data[0][k]))
        lines.append('    '+kind+' '+name+'.timeSamples = {')
        for st,u in zip(cfg['frames'],data):
            lines.append('        '+str(st['frame'])+': '+str(u[k])+',')
        lines.append('    }')
    return '\n'.join(lines+['}',''])


JSX = """// Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
// STAGES Lens Lab | Layered camera import. No media files or network access.
(function () {
    var p = __PAYLOAD__;
    if (!app.project) app.newProject();
    app.beginUndoGroup("Import Lens Lab camera");
    try {
        var comp = app.project.items.addComp(p.name,p.w,p.h,p.aspect,p.duration,p.fps);
        var cam = comp.layers.addCamera(p.name,[p.w/2,p.h/2]);
        cam.autoOrient = AutoOrientType.NO_AUTO_ORIENT;
        cam.comment = "100 px/m. Source start " + p.start + ". " + p.notes;
        var tr = cam.property("ADBE Transform Group"), op = cam.property("ADBE Camera Options Group");
        tr.property("ADBE Orientation").setValue([0,0,0]);
        var keys = p.keys, times = [], i, skipped = [];
        for (i=0;i<keys.length;++i) times.push(keys[i][0]);
        function put(group,name,index,optional) {
            var prop=group.property(name), values=[], j;
            if (!prop && optional) {skipped.push(name);return;}
            if (!prop) throw Error("Missing property " + name);
            for (j=0;j<keys.length;++j) values.push(keys[j][index]);
            try {
                prop.setValuesAtTimes(times,values);
                if (index===1) for (j=1;j<=prop.numKeys;++j) {
                    prop.setSpatialAutoBezierAtKey(j,false);
                    prop.setSpatialTangentsAtKey(j,[0,0,0],[0,0,0]);
                }
            } catch(err) {
                if (!optional) throw err;
                skipped.push(name);
            }
        }
        put(tr,"ADBE Position",1);
        put(tr,"ADBE Rotate X",2);
        put(tr,"ADBE Rotate Y",3);
        put(tr,"ADBE Rotate Z",4);
        put(op,"ADBE Camera Zoom",5);
        put(op,"ADBE Camera Depth of Field",8,true);
        put(op,"ADBE Camera Focus Distance",6,true);
        put(op,"ADBE Camera Aperture",7,true);
        put(op,"ADBE Iris Aspect Ratio",9,true);
        comp.openInViewer();
        if (p.notes || skipped.length) alert(p.notes + (skipped.length ? "\\nSet manually: "+skipped.join(", ") : ""));
    } finally {app.endUndoGroup();}
})();
"""


def jsx(cfg, keys):
    w,h=cfg['resolution']
    payload=dict(name='LL '+cfg['camera'],w=w,h=h,aspect=cfg['pixel_aspect'],fps=cfg['fps'],
                 start=cfg['start'],duration=(cfg['end']-cfg['start']+1)/cfg['fps'],
                 keys=keys,notes=' '.join(cfg['warnings']))
    return JSX.replace('__PAYLOAD__',json.dumps(payload,separators=(',',':'),allow_nan=False))


def write_bundle(path,cfg,usd,ae):
    path=Path(path)
    root=path.parent
    if not root.is_dir():
        raise ValueError('Choose an existing output folder')
    label=re.sub(r'[^\w .-]+','_',path.stem).strip(' .')[:96] or 'Camera'
    files = {'json':json.dumps(cfg,indent=2,ensure_ascii=False,allow_nan=False),
             'usda':usda(cfg,usd),'jsx':jsx(cfg,ae)}
    folder = root/label
    index=1
    while True:
        try:
            folder.mkdir()
            break
        except FileExistsError:
            index+=1
            folder=root/(label+'-'+str(index).zfill(2))
    try:
        for ext,text in files.items():
            with (folder/(label+'.'+ext)).open('x',encoding='utf-8') as f:
                f.write(text)
    except Exception:
        for ext in files:
            (folder/(label+'.'+ext)).unlink(missing_ok=True)
        folder.rmdir()
        raise
    return folder


class LL_OT_Export(bpy.types.Operator,ExportHelper):
    bl_idname = 'lens_lab.export'
    bl_label = 'Export camera package'
    bl_description = 'Write the current scene camera across the chosen range as USD, After Effects JSX and JSON. No media render'
    filename_ext = '.json'
    filter_glob: StringProperty(default='*.json',options={'HIDDEN'})
    check_existing: BoolProperty(default=False,options={'HIDDEN'})
    preview: BoolProperty(name='Use preview range',default=False)
    density: EnumProperty(name='Samples / frame',items=[('1','1','Frame centers'),('2','2','Half frames'),('4','4','Quarter frames')])

    def invoke(self,context,event):
        if context.scene.camera:
            self.filepath=bpy.path.clean_name(context.scene.camera.name)+'.json'
        return ExportHelper.invoke(self,context,event)

    def draw(self,context):
        l=self.layout
        s=context.scene
        l.label(text='Creates a new folder')
        l.label(text='USD  /  JSX  /  JSON')
        l.prop(self,'preview')
        a,b = (s.frame_preview_start,s.frame_preview_end) if self.preview else (s.frame_start,s.frame_end)
        l.label(text=f'Frames {a} – {b}')
        l.prop(self,'density')
        if any(m.camera for m in s.timeline_markers):
            l.label(text='One camera, ignores cuts',icon='INFO')

    def execute(self,context):
        try:
            cfg,u,a=gather(context,self.preview,int(self.density))
            path=write_bundle(bpy.path.abspath(self.filepath),cfg,u,a)
        except (ValueError,RuntimeError,OSError) as err:
            self.report({'ERROR'},str(err))
            return {'CANCELLED'}
        for msg in cfg['warnings']:
            self.report({'WARNING'},msg)
        self.report({'INFO'},f"{len(u)} camera samples written to {path}")
        return {'FINISHED'}
