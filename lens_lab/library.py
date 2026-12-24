# Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
# SPDX-License-Identifier: GPL-3.0-or-later
"""Published dimensions and working defaults remain separate throughout the UI and export."""
import json
from pathlib import Path
import bpy
from bpy.props import StringProperty
with Path(__file__).with_name('library.json').open(encoding='utf8') as file:
    _data=json.load(file)
GLASS=_data['lenses']
GATES=_data['gates']
GATE_ITEMS=[('KIT','Lens default','Use the reference gate suggested for each family'),
            ('HERE','Keep current','Keep the current physical width across lens changes')]
GATE_ITEMS.extend((k,r[0],f'{r[1]} × {r[2]} mm active area') for k,r in GATES.items())


def local_camera(ob):
    """Keep operator edits on this camera even after a linked duplicate."""
    data = ob.data
    if data.library or data.users > 1 + int(data.use_fake_user):
        ob.data = data.copy()
    return ob.data


def select_gate(cam,setting,width):
    if setting in GATES:
        _,width,height,_=GATES[setting]
        cam.sensor_height=height
        cam['ll_gate']=setting
    elif setting=='HERE':
        width=cam.sensor_width/cam.get('ll_squeeze',1)
    else:
        cam['ll_gate']='KIT'
    return width

def reference(cam):
    key=cam.get('ll_family')
    item=GLASS.get(key)
    if not item:
        return None
    rated=cam.get('ll_mark',cam.lens)
    row=next((r for r in item['data'] if abs(r[0]-rated)<.001),None)
    if not row:
        return None
    return dict(family=item['name'],marked_mm=row[0],zoom_end_mm=row[3] if len(row)>3 else None,
                max_aperture_T=row[1],minimum_focus_m=row[2],nominal_squeeze=item['squeeze'],
                source=item['source'],squeeze_reference=item.get('squeeze_reference'))

def gate_ref(cam):
    g=GATES.get(cam.get('ll_gate'))
    return dict(name=g[0],width_mm=g[1],height_mm=g[2],source=g[3]) if g else None

class LL_OT_Gate(bpy.types.Operator):
    bl_idname='lens_lab.set_gate'
    bl_label='Mount sensor'
    bl_description='Set horizontal film fit and sensor dimensions without changing output resolution or timeline'
    bl_options={'UNDO'}
    def execute(self,context):
        s=context.scene
        c=local_camera(s.camera)
        key=c.get('ll_family')
        base=GLASS[key]['width'] if key in GLASS else (24.9 if key in ('SCOPE','EDGE') else 36)
        c.sensor_width=select_gate(c,s.ll_gate,base)*c.get('ll_squeeze',1)
        c.sensor_fit='HORIZONTAL'
        return {'FINISHED'}

def draw_reference(l,s,c):
    ref=reference(c)
    if ref:
        m=ref['minimum_focus_m']
        label="T"+format(ref['max_aperture_T'],'g')+' max'
        if m:
            label+=f'   /   {m:.3g} m min'
        l.label(text=label,icon='INFO')
        if ref['zoom_end_mm']:
            l.label(text=f"{ref['marked_mm']:g} – {ref['zoom_end_mm']:g} mm zoom")
        if not ref['marked_mm']-.001<=c.lens<=(ref['zoom_end_mm'] or ref['marked_mm'])+.001:
            l.label(text='Focal length off mark',icon='INFO')
        if m and not c.dof.focus_object and c.dof.focus_distance*s.unit_settings.scale_length<m:
            l.label(text='Closer than listed minimum',icon='INFO')
    return ref

def draw_gate(l,s,c):
    l.prop(s,'ll_gate',text='')
    entry=GATES.get(s.ll_gate)
    if entry:
        l.label(text=f'{entry[1]} × {entry[2]} mm  /  Full sensor')
    l.operator('lens_lab.set_gate',text='Apply gate',icon='CAMERA_DATA')
    l.prop(c,'sensor_fit',text='Fit')
    g=gate_ref(c)
    if g:
        l.label(text='Base  /  '+g['name'])
        l.operator('wm.url_open',text='Sensor source',icon='URL').url=g['source']
    r=reference(c)
    if r:
        l.operator('wm.url_open',text='Lens source',icon='URL').url=r['source']
