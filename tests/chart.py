# SPDX-License-Identifier: GPL-3.0-or-later
# Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
"""Headless CPU compositor regression using a synthetic, scene-linear Rec.709 chart."""
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lens_lab as lab
from lens_lab import effects, film, nodes, stocks


WIDTH, HEIGHT = 512, 256


def setup_chart(scene):
    render = scene.render
    render.engine = 'CYCLES'
    scene.cycles.samples = 1
    render.threads_mode = 'FIXED'
    render.threads = 2
    render.compositor_device = 'CPU'
    render.resolution_x, render.resolution_y = WIDTH, HEIGHT
    render.resolution_percentage = 100
    render.use_compositing = True
    render.image_settings.file_format = 'OPEN_EXR'
    render.image_settings.color_depth = '32'
    render.image_settings.color_mode = 'RGBA'
    scene.frame_set(1)

    swatches = [
        (.18, .18, .18), (.9, .1, .05), (.07, .43, .18), (.1, .16, .76),
        (.95, .93, .7), (.002, .004, .003), (.48, .18, .12), (.58, .63, .9),
    ]
    pixels = np.ones((HEIGHT, WIDTH, 4), dtype=np.float32)
    pixels[:, :, :3] = np.repeat(swatches, WIDTH // len(swatches), axis=0)
    pixels[180:200, 110:130, :3] = 4  # HDR emitter for glow and scatter
    pixels[112:144, :, :3] = (np.arange(WIDTH) % 2)[None, :, None]
    pixels[80:96] *= .25  # Premultiplied translucent swatches
    img = bpy.data.images.new('Calibration chart', width=WIDTH, height=HEIGHT,
                              alpha=True, float_buffer=True)
    img.colorspace_settings.name = 'Linear Rec.709'
    img.alpha_mode = 'PREMUL'
    img.pixels.foreach_set(pixels.ravel())
    img.update()
    tree = bpy.data.node_groups.new('Chart', 'CompositorNodeTree')
    scene.compositing_node_group = tree
    tree.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    out = tree.nodes.new('NodeGroupOutput')
    raw = tree.nodes.new('CompositorNodeImage')
    raw.image = img
    tree.links.new(raw.outputs['Image'], out.inputs[0])
    return pixels


def finished(result):
    if result != {'FINISHED'}:
        raise AssertionError(f'Blender operator returned {result}')


def evaluate(scene):
    # Headless Blender may expose only a placeholder Viewer and zero Render Result
    # pixels. Save the real composite losslessly, then release both file and image.
    finished(bpy.ops.render.render(write_still=False))
    with tempfile.TemporaryDirectory(prefix='lens-lab-chart-') as folder:
        path = str(Path(folder) / 'result.exr')
        bpy.data.images['Render Result'].save_render(path, scene=scene)
        img = bpy.data.images.load(path, check_existing=False)
        try:
            assert img.size[:] == (WIDTH, HEIGHT), img.size[:]
            assert img.is_float and img.colorspace_settings.name == 'Linear Rec.709'
            output = np.empty((HEIGHT, WIDTH, 4), dtype=np.float32)
            img.pixels.foreach_get(output.ravel())
            assert np.isfinite(output).all()
            return output
        finally:
            bpy.data.images.remove(img)


def remove(scene, layer):
    finished(bpy.ops.lens_lab.layer(node=layer.name, action='REMOVE'))
    assert not nodes.stack(scene)


def check_stocks(scene, plate):
    # Cover the eight colors, including low values, plus the HDR and alpha patches.
    samples = [(32, x) for x in range(32, WIDTH, 64)] + [(190, 120), (84, 160)]
    high = 0.
    checked = 0
    for family, rows in stocks.ITEMS.items():
        scene.ll_stock_family = family
        for key, label, *_ in rows:
            scene.ll_stock = key
            finished(bpy.ops.lens_lab.stock())
            layer, = nodes.stack(scene)
            assert layer['ll_stock'] == label
            layer.inputs['Grain'].default_value = 0
            layer.inputs['Halation'].default_value = 0
            (settings, kind), = film.lut_params(scene)
            assert kind == stocks.STOCKS[key][-1]
            output = evaluate(scene)
            for y, x in samples:
                rgb, alpha = plate[y, x, :3].astype(float), float(plate[y, x, 3])
                expected = np.array(stocks.response(rgb / alpha, settings, kind)) * alpha
                high = max(high, float(np.max(abs(output[y, x, :3] - expected))))
                np.testing.assert_allclose(output[y, x, :3], expected, rtol=2e-6, atol=1e-6,
                                           err_msg=f'{label} at {(x, y)}')
            np.testing.assert_allclose(output[:, :, 3], plate[:, :, 3], atol=1e-6)
            checked += 1
        remove(scene, layer)
    assert checked == len(stocks.STOCKS)
    print(f'{checked} stock/print profiles × {len(samples)} samples, max RGB error {high:.3g}')


def check_texture(scene):
    scene.ll_stock_family = 'CineStill'
    finished(bpy.ops.lens_lab.stock())
    layer, = nodes.stack(scene)
    layer.inputs['Halation'].default_value = 0
    layer.inputs['Grain'].default_value = .05
    first = evaluate(scene)
    scene.frame_set(2)
    second = evaluate(scene)
    scene.frame_set(1)
    np.testing.assert_array_equal(evaluate(scene), first)
    a, b = first[:64, :64, 0], second[:64, :64, 0]
    assert min(a.std(), b.std(), (a - b).std()) > .001
    print(f'Grain frames 1/2, std {a.std():.6f} / {b.std():.6f}, delta std {(a-b).std():.6f}, replay exact')
    layer.inputs['Grain'].default_value = 0
    base = evaluate(scene)
    layer.inputs['Halation'].default_value = .15
    halo = evaluate(scene) - base
    red, green, blue = halo[190, 109, :3]
    assert red > green > blue > 0
    np.testing.assert_allclose(halo[32, 32], 0, atol=1e-6)
    print('Halation beside emitter', halo[190, 109, :3])
    remove(scene, layer)


def check_edge(scene, plate):
    finished(bpy.ops.lens_lab.edge())
    layer, = nodes.stack(scene)
    output = evaluate(scene)
    center = np.s_[128, 224:288, 0]
    edge = np.s_[128, 4:36, 0]
    np.testing.assert_allclose(output[center], plate[center], atol=1e-6)
    assert output[edge].std() < plate[edge].std() - .01
    print(f'Edge finish, alternating stripe std center {output[center].std():.6f}, edge {output[edge].std():.6f}')
    remove(scene, layer)


def check_effects(scene, plate):
    deltas = {}
    apertures = {}
    for family, rows in effects.ITEMS.items():
        scene.ll_fx_family = family
        for key, label, *_ in rows:
            scene.ll_fx = key
            finished(bpy.ops.lens_lab.fx())
            layer, = nodes.stack(scene)
            assert layer['ll_fx'] == label
            output = evaluate(scene)
            deltas[label] = float(np.max(abs(output[:, :, :3] - plate[:, :, :3])))
            if effects.ALL[key][2] == 'bokeh':
                # A radius below one pixel has no effect. At three pixels the
                # octagonal and round apertures sample identically on this chart.
                patch = output[168:212, 98:142, :3].copy()
                for name, prior in apertures.items():
                    assert np.max(abs(patch - prior)) > 1e-5, (name, label)
                apertures[label] = patch
            remove(scene, layer)
    unchanged = [name for name, delta in deltas.items() if delta < 1e-5]
    assert len(deltas) == len(effects.ALL)
    assert not unchanged, f'No measurable RGB change for {unchanged}'
    print(f'{len(apertures)} distinct aperture responses at default radius')
    print(f'{len(deltas)} effect presets changed RGB, smallest peak change {min(deltas.values()):.6f}')


if __name__ == '__main__':
    if not bpy.app.background or bpy.data.filepath:
        raise RuntimeError('Run with standalone bpy in a fresh background process')
    lab.register()
    try:
        scene = bpy.context.scene
        print('Blender', bpy.app.version_string, 'CPU compositor', WIDTH, HEIGHT, flush=True)
        plate = setup_chart(scene)
        np.testing.assert_array_equal(evaluate(scene), plate)
        check_stocks(scene, plate)
        check_texture(scene)
        check_edge(scene, plate)
        check_effects(scene, plate)
    finally:
        lab.unregister()
