# Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
# SPDX-License-Identifier: GPL-3.0-or-later
"""Native hierarchies. Cameras continue to work without the sidebar."""
from math import radians
import bpy
from mathutils import Matrix, Vector
from bpy.props import EnumProperty
from bpy.types import Operator
from .library import local_camera

RIGS = [('DOLLY', 'Dolly', 'Travel along the optical axis, truck and pedestal'),
        ('ORBIT', 'Orbit', 'Orbit the focal plane and change radius'),
        ('JIB', 'Jib', 'Swing a boom around a level base with a free camera head')]


def axial_focus(obj, deps):
    dof = obj.data.dof
    if not dof.focus_object:
        return dof.focus_distance
    subject = dof.focus_object.evaluated_get(deps)
    point = subject.matrix_world.translation
    if dof.focus_subtarget and subject.pose:
        bone = subject.pose.bones.get(dof.focus_subtarget)
        if bone:
            point = subject.matrix_world @ bone.head
    return abs((point - obj.matrix_world.translation).dot(obj.matrix_world.col[2].xyz.normalized()))


def new_empty(col, name, parent=None, shape='PLAIN_AXES'):
    ob = bpy.data.objects.new(name, None)
    col.objects.link(ob)
    ob.empty_display_type = shape
    ob.empty_display_size = 0.32
    ob.parent = parent
    return ob


def get_rig(cam):
    if not cam or cam.get('ll_rig') not in {r[0] for r in RIGS}:
        return None
    head = cam.parent
    base = head.parent if head else None
    anchor = base.parent if base else None
    if anchor and anchor.get('ll_anchor'):
        return cam['ll_rig'], anchor, base, head
    return None


class LL_OT_Rig(Operator):
    bl_idname = 'lens_lab.add_rig'
    bl_label = 'Create camera rig'
    bl_options = {'REGISTER', 'UNDO'}
    bl_description = 'Create a new shot at the scene camera pose. Keep the original camera and keys intact'
    kind: EnumProperty(items=RIGS, name='Movement')

    def execute(self, context):
        s = context.scene
        deps = context.evaluated_depsgraph_get()
        source = s.camera if s.camera and s.camera.type == 'CAMERA' else None
        unit = s.unit_settings.scale_length
        title = 'LL ' + self.kind.title()
        if source:
            ref = source.evaluated_get(deps)
            pose = ref.matrix_world.to_quaternion().to_matrix().to_4x4()
            pose.translation = ref.matrix_world.translation
            data = source.data.copy()
            data.animation_data_clear()
            if ref.data.type == 'PERSP':
                for key in ('lens','sensor_width','sensor_height','sensor_fit','shift_x','shift_y','clip_start','clip_end'):
                    setattr(data, key, getattr(ref.data,key))
                for key in ('use_dof','focus_object','focus_subtarget','focus_distance','aperture_ratio','aperture_fstop','aperture_blades','aperture_rotation'):
                    setattr(data.dof, key, getattr(ref.data.dof,key))
                dist = axial_focus(ref, deps)
            else:
                data.type = 'PERSP'
                dist = 6 / unit
                self.report({'WARNING'}, 'New rig is perspective. The source uses a different projection')
            data.name = title + ' lens'
        else:
            pose = Matrix.Rotation(radians(90),4,'X')
            pose.translation = Vector((0,-6,1.6)) / unit
            data = bpy.data.cameras.new(title + ' lens')
            data.lens = 35
            dist = data.dof.focus_distance = 6 / unit
        col = bpy.data.collections.new(title)
        s.collection.children.link(col)
        anchor = new_empty(col, title + ' • reference')
        anchor['ll_anchor'] = True
        base = new_empty(col, title + ' • movement', anchor, 'ARROWS')
        head = new_empty(col, title + ' • head', base, 'CIRCLE')
        head.rotation_mode = 'YXZ'
        if self.kind == 'ORBIT':
            radius = max(dist, 0.01 / unit)
            anchor.matrix_world = pose @ Matrix.Translation((0,0,-radius))
            head.location.z = radius
            base.rotation_mode = 'YXZ'
        elif self.kind == 'JIB':
            arm = 3.0 / unit
            anchor.location = pose.translation - Vector((arm,0,0))
            head.location.x = arm
            head.rotation_euler = pose.to_euler('YXZ')
        else:
            anchor.matrix_world = pose
        cam = bpy.data.objects.new(title + ' • camera', data)
        col.objects.link(cam)
        cam.parent = head
        cam['ll_rig'] = self.kind
        if source:
            cam['ll_previous'] = source
        s.camera = cam
        if context.space_data and context.space_data.type == 'VIEW_3D' and not context.space_data.use_local_camera:
            context.space_data.camera = cam
        return {'FINISHED'}


class LL_OT_Previous(Operator):
    bl_idname = 'lens_lab.previous'
    bl_label = 'Return to source'
    bl_description = 'Switch the scene back to the previous camera, keeping this rig available'
    bl_options = {'UNDO'}

    def execute(self, context):
        s = context.scene
        prev = s.camera.get('ll_previous') if s.camera else None
        if not prev or prev.name not in s.objects:
            self.report({'WARNING'}, 'Source camera no longer in this scene')
            return {'CANCELLED'}
        s.camera = prev
        return {'FINISHED'}


class LL_OT_Target(Operator):
    bl_idname = 'lens_lab.target'
    bl_label = 'Place focus marker'
    bl_description = 'Place a world-space focus marker on axis or release it while retaining focus'
    bl_options = {'UNDO'}

    def execute(self, context):
        cam = context.scene.camera
        dof = local_camera(cam).dof
        deps = context.evaluated_depsgraph_get()
        ev = cam.evaluated_get(deps)
        if dof.focus_object:
            distance = axial_focus(ev, deps)
            dof.focus_object = None
            dof.focus_subtarget = ''
            dof.focus_distance = distance
        else:
            target = new_empty(context.collection, 'LL • Focus', shape='SPHERE')
            target.empty_display_size = 0.08 / context.scene.unit_settings.scale_length
            target.location = ev.matrix_world.translation - ev.matrix_world.col[2].xyz.normalized()*dof.focus_distance
            dof.focus_object = target
            dof.focus_subtarget = ''
            dof.use_dof = True
        return {'FINISHED'}


def local_action(data):
    """Copy shared animation before writing keys, retaining the active slot."""
    anim = data.animation_data
    action = anim and anim.action
    if action and (action.library or action.users > 1 + int(action.use_fake_user)):
        slot = anim.action_slot
        anim.action = action.copy()
        if slot:
            anim.action_slot = anim.action.slots[slot.identifier]


class LL_OT_Key(Operator):
    bl_idname = 'lens_lab.key'
    bl_label = 'Insert keyframes'
    bl_options = {'UNDO'}
    bl_description = 'Insert keys for this rig or lens at the current frame'
    mode: EnumProperty(items=[('RIG','Move','Base and head'),('LENS','Lens','Focal length, gate, shift, aperture and focus')])

    def execute(self, context):
        cam = context.scene.camera
        if self.mode == 'RIG':
            rig = get_rig(cam)
            if not rig:
                return {'CANCELLED'}
            for ob in rig[2:]:
                local_action(ob)
                for key in ('location','rotation_euler'):
                    ob.keyframe_insert(data_path=key, group='Lens Lab')
        else:
            data = local_camera(cam)
            local_action(data)
            keys = ['lens','sensor_width','sensor_height','shift_x','shift_y',
                    'dof.aperture_fstop','dof.aperture_ratio','dof.aperture_rotation']
            if data.bl_rna.properties['sensor_fit'].is_animatable:
                keys.append('sensor_fit')
            if type(data.get('ll_squeeze')) in (float, int):
                # Older kit values can be integer ID properties. Allow fractional keys.
                data['ll_squeeze'] = float(data['ll_squeeze'])
                keys.append('["ll_squeeze"]')
            if not data.dof.focus_object:
                keys.append('dof.focus_distance')
            for key in keys:
                data.keyframe_insert(data_path=key, group='Lens Lab')
        return {'FINISHED'}
