# Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise every selectable entry through the Blender search operator."""
import sys
from pathlib import Path
import bpy
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lens_lab as lab
from lens_lab import optics, film, library, nodes

lab.register()
try:
    s = bpy.context.scene
    op = bpy.ops.lens_lab.find
    assert op() == {'CANCELLED'}
    length = len(library.GATES) + sum(map(len, optics.FOCALS.values())) + len(film.STOCKS)
    assert len(lab.CATALOG) == length
    before = (s.frame_current, s.render.resolution_x, s.render.resolution_y)
    for key, (name, kind, group, value) in lab.CATALOG.items():
        assert op(entry=key) == {'FINISHED'}, (key, name)
        c = s.camera.data
        if kind == 'Sensor':
            assert c['ll_gate'] == s.ll_gate == group
            assert abs(c.sensor_width - library.GATES[group][1]) < .0001
        elif kind == 'Glass':
            assert c['ll_family'] == s.ll_family == group
            assert abs(c.lens - value) < .0001
            assert abs(c['ll_mark'] - value) < .0001
        else:
            assert s.ll_stock_family == group and s.ll_stock == value
            assert any(n.get('ll_stock') == film.STOCKS[value][0] for n in nodes.stack(s))
    assert before == (s.frame_current, s.render.resolution_x, s.render.resolution_y)
    s.camera = None
    assert not op.poll()
    print('Search entries applied:', length)
finally:
    lab.unregister()

