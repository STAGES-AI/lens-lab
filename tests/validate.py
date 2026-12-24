# Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
# SPDX-License-Identifier: GPL-3.0-or-later
"""Run with bpy and usd-core in a development interpreter, separate from production files."""
from pathlib import Path
import sys, os, math, json, tempfile, subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bpy as b
from mathutils import Matrix,Vector,Euler
import lens_lab as lab
from lens_lab import bridge,optics,rigs
from math import radians
def near(x,y,tol=0.00004):
    assert abs(x-y)<tol, (x,y)
def pose(a,b):
    for i in range(4):
        for j in range(4):
            near(a[i][j],b[i][j])

def shared_cameras(s,op):
    cam=s.camera
    peer=cam.copy()
    s.collection.objects.link(peer)

    def settings(data):
        return lab.presets.pack(data),data.dof.focus_object,data.dof.focus_distance

    def isolated(operation,**args):
        original=peer.data=cam.data
        before=settings(original)
        assert operation(**args)=={'FINISHED'}
        assert peer.data==original and cam.data!=original, operation
        assert settings(original)==before, operation

    for family,mark in (('AM',35),('CA',32)):
        isolated(op.lens,family=family,mm=36)
        near(cam.data.lens,36)
        near(lab.library.reference(cam.data)['marked_mm'],mark)
    s.ll_gate='A35'
    isolated(op.set_gate)
    width=lab.library.GATES[s.ll_gate][1]
    near(cam.data.sensor_width,width*2)
    isolated(op.squeeze,ratio=1.5)
    near(cam.data.sensor_width,width*1.5)
    isolated(op.target)
    assert cam.data.dof.focus_object
    isolated(op.target)
    assert not cam.data.dof.focus_object
    assert op.hold(mode='MARK')=={'FINISHED'}
    cam.data.lens=50
    isolated(op.hold,mode='VIEW')
    near(cam.data.lens,36)
    cam.data.dof.focus_distance*=2
    isolated(op.hold,mode='SIZE')
    near(cam.data.lens,72)
    print('Shared camera isolation for mount, gate, squeeze, target, release and both framing matches. Off-mark focal and tie resolved')

    s.frame_set(101)
    cam.data.sensor_fit='VERTICAL'
    cam.data.sensor_height=14
    cam.data.keyframe_insert(data_path='lens')
    isolated(op.key,mode='LENS')
    anim=cam.data.animation_data
    assert anim.action!=peer.data.animation_data.action

    # Even independent camera data may point at the exact same action and slot.
    peer.data.animation_data.action=anim.action
    peer.data.animation_data.action_slot=anim.action_slot
    s.frame_set(108)
    assert op.squeeze(ratio=1.33)=={'FINISHED'}
    cam.data.sensor_height=22
    assert op.key(mode='LENS')=={'FINISHED'}
    assert anim.action!=peer.data.animation_data.action
    fit_keyed=cam.data.bl_rna.properties['sensor_fit'].is_animatable
    for frame,h,ratio,fit in ((101,14,1.5,'VERTICAL'),(108,22,1.33,'HORIZONTAL')):
        s.frame_set(frame)
        near(cam.data.sensor_height,h)
        near(cam.data['ll_squeeze'],ratio)
        near(cam.data.sensor_width/cam.data['ll_squeeze'],width)
        if fit_keyed:
            assert cam.data.sensor_fit==fit
        near(peer.data.sensor_height,14)
        near(peer.data['ll_squeeze'],1.5)
    print('Shared lens actions isolated. Vertical gate and squeeze scrubbed at both marks. Fit animatable',fit_keyed)

def run():
    s=b.context.scene
    print('Runtime', b.app.version_string)
    s.frame_start=101
    s.frame_end=108
    s.render.fps=24
    s.render.fps_base=1.001
    s.render.resolution_x=1920
    s.render.resolution_y=804
    s.render.resolution_percentage=100
    s.render.use_motion_blur=True
    s.render.motion_blur_shutter=.5
    s.unit_settings.scale_length=.1
    s.frame_set(104,subframe=0.25)
    src=s.camera
    src.data.lens=47
    src.data.dof.focus_distance=55
    src.data.keyframe_insert(data_path='lens')
    src.keyframe_insert(data_path='location')
    b.context.view_layer.update()
    current=src.matrix_world.copy()
    op=b.ops.lens_lab
    for kind in ('JIB','DOLLY','ORBIT'):
        assert op.add_rig(kind=kind)=={'FINISHED'}
        b.context.view_layer.update()
        rig=s.camera
        pose(rig.matrix_world,current)
        assert rig.data!=src.data and not rig.data.animation_data
        near(rig.data.lens,47)
        _,anchor,base,head=rigs.get_rig(rig)
        assert op.key(mode='RIG')=={'FINISHED'}
        if kind!='ORBIT':
            assert op.previous()=={'FINISHED'} and s.camera==src
    print('3 rigs preserve pose, source, lens and animation')
    for family,focals in optics.FOCALS.items():
        for mm in focals:
            assert op.lens(family=family,mm=mm)=={'FINISHED'}
            near(rig.data.lens,mm)
            near(rig.data.sensor_width,optics.KITS[family][1]*optics.KITS[family][2])
            near(rig.data.dof.focus_distance,55)
            if family in lab.library.GLASS:
                ref=lab.library.reference(rig.data)
                near(ref['max_aperture_T'],rig.data.dof.aperture_fstop)
                assert ref['source'].startswith('https://')
    for key,g in lab.library.GATES.items():
        s.ll_gate=key
        op.set_gate()
        near(rig.data.sensor_width,g[1])
        near(rig.data.sensor_height,g[2])
    s.ll_gate='KIT'
    print('Lens choices',sum(map(len,optics.FOCALS.values())),'sensor formats',len(lab.library.GATES))
    assert src.data.lens==47 and src.data.animation_data.action
    op.lens(family='SCOPE',mm=50)
    for ratio in (2,1.33,1.8,1.5,1):
        op.squeeze(ratio=ratio)
        near(rig.data.sensor_width,24.9*ratio)
    with tempfile.TemporaryDirectory() as tmp:
        label = str(Path(tmp)/'scope.lens.json')
        assert op.save_glass(filepath=label)=={'FINISHED'}
        credit='Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027'
        assert credit in Path(label).read_text(encoding='utf-8')
        op.lens(family='CLEAN',mm=24)
        rig.data.dof.focus_distance=45
        peer=rig.copy()
        s.collection.objects.link(peer)
        assert op.load_glass(filepath=label)=={'FINISHED'}
        assert peer.data!=rig.data and peer.data.lens==24
        assert rig.data['ll_family']=='SCOPE'
        near(rig.data.lens,50)
        near(rig.data.dof.focus_distance,45)
        rig.data.dof.focus_distance=55
        print('Portable glass round-trip kept the new focus mark')
    assert op.target()=={'FINISHED'}
    b.context.view_layer.update()
    obj=rig.data.dof.focus_object
    near((obj.matrix_world.translation-rig.matrix_world.translation).length,55)
    obj.location+=rig.matrix_world.col[0].xyz*2.0
    b.context.view_layer.update()
    assert op.target()=={'FINISHED'}
    near(rig.data.dof.focus_distance,55)
    print('5 squeeze settings / off-axis focus target and release')
    op.lens(family='EDGE',mm=32)
    assert op.edge()=={'FINISHED'}
    n=optics.edge(s)
    assert n and not n.mute
    assert op.edge()=={'FINISHED'} and n.mute
    assert op.edge()=={'FINISHED'} and not n.mute
    near(n.inputs['Blend'].default_value,0.65)
    assert all(link.is_valid for t in b.data.node_groups for link in t.links)
    assert len([n for n in s.compositing_node_group.nodes if n.get('ll_finish')])==1
    print('17 internal edge links / bypass and re-enable / single effect')
    rig.data.shift_x=.12
    rig.data.shift_y=-.03
    s.frame_set(101)
    op.key(mode='LENS')
    op.key(mode='RIG')
    s.frame_set(108)
    head.location.z=45
    base.rotation_euler.y=0.5
    head.rotation_euler.z=-.2
    rig.data.lens=62
    rig.data.dof.focus_distance=45
    op.key(mode='LENS')
    op.key(mode='RIG')
    s.frame_set(104,subframe=0.25)
    cfg,u,ae=bridge.gather(b.context,False,4)
    assert len(u)==29 and cfg['warnings']
    assert s.frame_current==104 and abs(s.frame_subframe-.25)<.00001 and s.camera==rig
    near(u[0]['focalLength'],.32)
    near(u[-1]['focalLength'],.62)
    near(u[0]['horizontalApertureOffset'],.02988)
    near(u[-1]['focusDistance'],4.5)
    near(u[0]['shutter_open'],-.25)
    for st,a in zip(cfg['frames'],ae):
        x,y,z=a[2:5]
        m=Matrix(st['world_m'])
        adjust=Matrix.Rotation(radians(90),3,'X') @ m.to_3x3() @ Matrix.Rotation(radians(180),3,'X')
        pose(Euler(tuple(map(radians,(x,y,z))),'ZYX').to_matrix().to_4x4(),adjust.to_4x4())
        near(a[5],1920*st['focal_mm']/st['aperture_mm'][0],.002)
    with tempfile.TemporaryDirectory() as tmp:
        package=Path(tmp)/'Shot.json'
        assert op.export(filepath=str(package),density='4')=={'FINISHED'}
        path=Path(tmp)/'Shot'/'Shot'
        assert json.loads(path.with_suffix('.json').read_text(encoding='utf-8'))==cfg
        for ext in ('.json','.usda','.jsx'):
            assert credit in path.with_suffix(ext).read_text(encoding='utf-8'),ext
        assert bridge.write_bundle(package,cfg,u,ae).name=='Shot-02'
        subprocess.run(['node','--check'],input=path.with_suffix('.jsx').read_bytes(),check=True)
        subprocess.run([sys.executable,str(Path(__file__).with_name('check_usd.py')),str(path)],check=True)
        print('29 samples, units, offsets, XYZ recovery, 23.976 fps, subframe restore, JSX syntax, collision-safe export')
    s.camera=None
    assert op.add_rig(kind='DOLLY')=={'FINISHED'}
    b.context.view_layer.update()
    near(s.camera.matrix_world.translation.z,16)
    s.camera.data.sensor_fit='VERTICAL'
    s.camera.data.sensor_height=14
    s.render.pixel_aspect_x=1.5
    w,h,_,_=optics.field(s.camera.data,s)
    near(w/h,1.5*1920/804)
    near(h,14)
    print('Empty scene, vertical fit and non-square pixels')
    shared_cameras(s,op)
lab.register()
try:
    run()
finally:
    lab.unregister()
assert not hasattr(b.types.Scene,'ll_family')
print('Registration cleanup OK')
