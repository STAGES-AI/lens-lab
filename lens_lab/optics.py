# Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
# SPDX-License-Identifier: GPL-3.0-or-later
"""Lens recipes use Blender camera data. The optional finish lives in a single compositor group."""
import math
from . import library, rigs
import bpy
from bpy.types import Operator
from bpy.props import EnumProperty, FloatProperty

# Name, horizontal entrance gate in mm, factor, f number, blades, blade clocking, bokeh ratio
KITS = {
    'CLEAN': ('Clean',36,1,4,0,0,1),
    'SPHERE': ('Spherical',36,1,2.8,9,10,1),
    'SCOPE': ('Anamorphic',24.9,1.5,2.8,11,8,1.5),
    'EDGE': ('Soft edge',24.9,1,2.1,8,22.5,1),
}
FOCALS = {'CLEAN':(24,35,50,85), 'SPHERE':(18,25,35,50,85,135),
          'SCOPE':(32,40,50,75,100), 'EDGE':(32,)}
for key,item in library.GLASS.items():
    KITS[key]=(item['name'],item['width'],item['squeeze'],item['data'][0][1],item['blades'],0,item['squeeze'])
    FOCALS[key]=tuple(r[0] for r in item['data'])
FAMILIES = [(k,v[0],v[0]+' lens family') for k,v in KITS.items()]


def field(cam, scene):
    points = cam.view_frame(scene=scene)
    xs = [v.x*cam.lens/-v.z for v in points]
    ys = [v.y*cam.lens/-v.z for v in points]
    w,h = max(xs)-min(xs), max(ys)-min(ys)
    return w, h, (min(xs)+max(xs))/2, (min(ys)+max(ys))/2


def angles(cam, scene):
    w,h,x,y = field(cam, scene)
    def angle(d,off):
        return math.degrees(math.atan2(off+d/2,cam.lens) - math.atan2(off-d/2,cam.lens))
    return angle(w,x),angle(h,y)


class LL_OT_Lens(Operator):
    bl_idname = 'lens_lab.lens'
    bl_label = 'Mount lens'
    bl_description = 'Load this lens on the scene camera. Keep focus, shift, framing format and timeline. The scene edge finish is controlled separately'
    bl_options = {'REGISTER','UNDO'}
    family: EnumProperty(items=FAMILIES)
    mm: FloatProperty(name='Focal length', min=1, max=5000, default=35)

    def execute(self, context):
        ob = context.scene.camera
        if not ob or ob.type != 'CAMERA' or ob.data.type != 'PERSP':
            self.report({'WARNING'}, 'Choose a perspective camera or create a rig')
            return {'CANCELLED'}
        _,width,squeeze,stop,blades,rot,ratio = KITS[self.family]
        mark = self.mm
        if self.family in library.GLASS:
            # Redo exposes a continuous focal length. Keep a marked lens for
            # reference even when the user dials a focal between two primes.
            def proximity(row):
                first = row[0]
                last = row[3] if len(row)>3 else first
                return max(first-self.mm, self.mm-last, 0), abs(first-self.mm)
            row=min(library.GLASS[self.family]['data'], key=proximity)
            mark,stop=row[:2]
        cam = library.local_camera(ob)
        width=library.select_gate(cam,context.scene.ll_gate,width)
        cam['ll_mark']=mark
        cam['ll_family'] = self.family
        cam['ll_squeeze'] = float(squeeze)
        cam.sensor_fit = 'HORIZONTAL'
        cam.sensor_width = width * squeeze
        cam.lens = self.mm
        d = cam.dof
        d.use_dof = self.family != 'CLEAN'
        d.aperture_fstop = stop
        d.aperture_blades = blades
        d.aperture_rotation = math.radians(rot)
        d.aperture_ratio = ratio
        return {'FINISHED'}


class LL_OT_Squeeze(Operator):
    bl_idname = 'lens_lab.squeeze'
    bl_label = 'Set squeeze'
    bl_description = 'Keep physical gate width and focal length while changing horizontal coverage and bokeh. Output stays desqueezed'
    bl_options = {'UNDO'}
    ratio: FloatProperty(default=1.5, min=1, max=3, precision=2)

    def execute(self, context):
        cam = library.local_camera(context.scene.camera)
        width = cam.sensor_width / cam.get('ll_squeeze',1.0)
        cam.sensor_fit = 'HORIZONTAL'
        cam.sensor_width = width * self.ratio
        cam['ll_squeeze'] = self.ratio
        cam.dof.aperture_ratio = self.ratio
        return {'FINISHED'}


def shared_tree(tree):
    return bool(tree and (tree.library or tree.users > 1 + int(tree.use_fake_user)))


def local_tree(scene):
    """Split only the scene graph. The layer's shader internals stay reusable."""
    tree = scene.compositing_node_group
    if shared_tree(tree):
        tree = tree.copy()
        scene.compositing_node_group = tree
        rigs.local_action(tree)
    return tree


def edge(scene):
    from .nodes import stack
    return next((n for n in reversed(stack(scene)) if n.get('ll_finish') == 1),None)


def socket(node, name, out=False):
    return next(s for s in (node.outputs if out else node.inputs) if s.enabled and s.name==name)


def edge_group():
    t = bpy.data.node_groups.new('LL • Field falloff', 'CompositorNodeTree')
    t.interface.new_socket(name='Image', in_out='INPUT', socket_type='NodeSocketColor')
    for name,val,lo,hi,desc in [
        ('Blend',0.65,0,1,'Maximum softening at the outer edge'),
        ('Clear radius',0.24,0,0.49,'Sharp radius in normalized image coordinates'),
        ('Blur per 1K',3.5,0,30,'Gaussian size in pixels per 1000 pixels of image width')]:
        s = t.interface.new_socket(name=name,in_out='INPUT',socket_type='NodeSocketFloat')
        if name == 'Blend':
            s.subtype = 'FACTOR'
        s.min_value, s.max_value, s.default_value, s.description = lo,hi,val,desc
    t.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')

    def add(tp,x,y,label):
        n=t.nodes.new(tp)
        n.location = (x,y)
        n.label = label
        n.width = 168
        return n
    link = t.links.new
    src = add('NodeGroupInput', -1100, 180, 'Plate')
    dst = add('NodeGroupOutput', 660, 180, 'Same frame')
    pos = add('CompositorNodeImageCoordinates',-860,420,'Screen UV')
    link(src.outputs['Image'],pos.inputs[0])
    radius = add('ShaderNodeVectorMath',-630,420,'Optical center')
    radius.operation = 'DISTANCE'
    link(pos.outputs['Normalized'],radius.inputs[0])
    center = radius.inputs[1].default_value
    center[0] = center[1] = 0.5
    ramp = add('ShaderNodeMapRange',-390,420,'Smooth shoulder')
    ramp.interpolation_type = 'SMOOTHSTEP'
    link(radius.outputs['Value'],ramp.inputs[0])
    link(src.outputs['Clear radius'],ramp.inputs['From Min'])
    ramp.inputs['From Max'].default_value = 0.58
    amount = add('ShaderNodeMath',-100,420,'Edge weight')
    amount.operation = 'MULTIPLY'
    link(ramp.outputs[0],amount.inputs[0])
    link(src.outputs['Blend'],amount.inputs[1])
    info = add('CompositorNodeImageInfo',-860,-190,'Image size')
    link(src.outputs[0],info.inputs[0])
    split = add('ShaderNodeSeparateXYZ',-640,-190,'Width')
    link(info.outputs['Dimensions'],split.inputs[0])
    unit = add('ShaderNodeMath',-420,-190,'Per 1000 px')
    unit.operation='MULTIPLY'
    unit.inputs[1].default_value = 0.001
    link(split.outputs[0],unit.inputs[0])
    size=add('ShaderNodeMath',-190,-190,'Blur radius')
    size.operation='MULTIPLY'
    link(src.outputs['Blur per 1K'],size.inputs[0])
    link(unit.outputs[0],size.inputs[1])
    blur=add('CompositorNodeBlur',50,-60,'Gaussian falloff')
    link(src.outputs[0],blur.inputs['Image'])
    link(size.outputs[0],blur.inputs['Size'])
    mix=add('ShaderNodeMix',365,180,'Clear center')
    mix.data_type='RGBA'
    link(amount.outputs[0],socket(mix,'Factor'))
    link(src.outputs[0],socket(mix,'A'))
    link(blur.outputs[0],socket(mix,'B'))
    link(socket(mix,'Result',True),dst.inputs[0])
    return t


def insert(scene, layer, factory=edge_group, label='Lens Lab  •  Edge finish', tag='ll_finish'):
    old = scene.compositing_node_group
    if old:
        outs = [n for n in old.nodes if n.type == 'GROUP_OUTPUT' and n.is_active_output]
        if not outs or not outs[0].inputs or outs[0].inputs[0].type!='RGBA' or not outs[0].inputs[0].is_linked:
            raise ValueError('Connect the first color output in the existing compositor first')
    group = factory()
    tree = local_tree(scene) if old else bpy.data.node_groups.new('LL • Scene finish','CompositorNodeTree')
    if old:
        out = tree.nodes[outs[0].name]
        src = out.inputs[0].links[0].from_socket
    else:
        tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
        out = tree.nodes.new('NodeGroupOutput')
        out.location = (360,0)
        plate = tree.nodes.new('CompositorNodeRLayers')
        plate.layer = layer
        plate.location = (-280,0)
        src = plate.outputs['Image']
    n = tree.nodes.new('CompositorNodeGroup')
    n.node_tree = group
    n.label = label
    n[tag] = 1
    n.width = 218
    n.location = out.location.x - 285, out.location.y - (260 if old else 0)
    if old and src.node.get('ll_finish') or old and src.node.get('ll_stack'):
        n.location=src.node.location.x+285, src.node.location.y
        out.location.x=max(out.location.x, n.location.x + 285)
    try:
        tree.links.new(src,n.inputs[0])
        tree.links.new(n.outputs[0],out.inputs[0])
        if not old:
            scene.compositing_node_group = tree
    except Exception:
        tree.nodes.remove(n)
        if old and not out.inputs[0].is_linked:
            tree.links.new(src, out.inputs[0])
        raise
    return n


class LL_OT_Edge(Operator):
    bl_idname = 'lens_lab.edge'
    bl_label = 'Edge finish'
    bl_description = 'Add or bypass one scene-wide compositor effect. No crop, zoom, automatic vignette or picture movement'
    bl_options = {'UNDO'}

    def execute(self, context):
        s = context.scene
        n = edge(s)
        if n:
            n = local_tree(s).nodes[n.name]
            n.mute = not n.mute
        else:
            try:
                insert(s,context.view_layer.name)
            except ValueError as exc:
                self.report({'ERROR'}, str(exc))
                return {'CANCELLED'}
        return {'FINISHED'}
