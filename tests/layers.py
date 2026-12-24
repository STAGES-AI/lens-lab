# Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
# SPDX-License-Identifier: GPL-3.0-or-later
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bpy as b
import lens_lab as lab
from lens_lab import film,effects,nodes
lab.register()
op=b.ops.lens_lab
s=b.context.scene
try:
    print('Initial',s.ll_stock_family,s.ll_stock,s.ll_fx_family,s.ll_fx)
    assert op.stock()=={'FINISHED'}
    initial=nodes.stack(s)[0]
    assert initial.inputs['Contrast'].default_value>1
    count=0
    for cat,opts in film.ITEMS.items():
        s.ll_stock_family=cat
        for key,label,*_ in opts:
            s.ll_stock=key
            assert op.stock()=={'FINISHED'}
            n=next(x for x in nodes.stack(s) if x.get('ll_stock')==label)
            assert all(l.is_valid for l in n.node_tree.links)
            for name,v in zip(film.FIELDS,film.STOCKS[key][3:-1]):
                assert abs(n.inputs[name].default_value-v)<.00001,(key,name)
            count+=1
    print('All stock profiles exercised:',count)
    assert len(nodes.stack(s))==2
    assert len(film.lut_params(s))==2
    print('LUT source stack:', [n['label'] for n in nodes.describe(s)])
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/'Stack.cube'
        assert op.lut(filepath=str(path),size='33')=={'FINISHED'}
        rows=path.read_text(encoding='utf-8').splitlines()
        assert 'Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027' in rows[0]
        assert 'LUT_3D_SIZE 33' in rows
        values=rows[rows.index('DOMAIN_MAX 1 1 1')+1:]
        assert len(values)==33**3
        for r,g,blue in ((0,0,0),(13,7,23),(32,32,32),(32,0,0),(0,0,32)):
            expected=[r/32,g/32,blue/32]
            for settings,kind in film.lut_params(s):
                expected=film.response(expected,settings,kind)
            actual=list(map(float,values[r+33*g+33**2*blue].split()))
            assert len(actual)==3 and max(abs(a-e) for a,e in zip(actual,expected))<1e-7
        print('33³ stock and print LUT credit, RGB order and response verified')
    total=0
    for category,opts in effects.ITEMS.items():
        s.ll_fx_family=category
        for key,label,*_ in opts:
            s.ll_fx=key
            assert op.fx()=={'FINISHED'}
            n=nodes.stack(s)[-1]
            assert n['ll_fx']==label
            assert all(l.is_valid for l in n.node_tree.links)
            snapshot=nodes.describe(s)
            assert snapshot[-1]['active']
            assert op.layer(node=n.name,action='TOGGLE')=={'FINISHED'}
            assert not nodes.describe(s)[-1]['active']
            assert op.layer(node=n.name,action='REMOVE')=={'FINISHED'}
            assert len(nodes.stack(s))==2
            total+=1
    print('Effects added, bypassed, removed:',total)
    op.lens(family='SCOPE',mm=50)
    op.hold(mode='MARK')
    angle=lab.optics.angles(s.camera.data,s)
    s.ll_gate='A265'
    op.set_gate()
    op.hold(mode='VIEW')
    np=lab.optics.angles(s.camera.data,s)
    assert max(abs(a-b) for a,b in zip(np,angle))<.0001
    focal=s.camera.data.lens
    s.camera.data.dof.focus_distance*=2
    op.hold(mode='SIZE')
    assert abs(s.camera.data.lens-2*focal)<.0001
    print('Framing memory verified')
finally:
    lab.unregister()
