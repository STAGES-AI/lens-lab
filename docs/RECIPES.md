[STAGES Lens Lab](../README.md) / Camera department

# Three camera setups and a moving light test

Give the camera something to measure. Put one object close to the lens, a subject at the focus mark and a row of small lights well behind it. Leave one light near the edge of frame. That light will tell you when the field treatment starts to work.

## Load a preset

Open a linked JSON file below, use **Download raw file**, and keep the `.lens.json` suffix. In Blender select the scene camera, open **Lens Lab → Lens presets → Load** and choose the file. The preset carries sensor fit and dimensions, focal length, squeeze, depth-of-field switch and iris settings. Set your own focus target, movement and scene finish. Existing animation can take over again when the frame changes.

| Download | Lens and gate | Starting point |
|---|---|---|
| [Orbit 50](../examples/orbit-50.lens.json) | 50 mm · 36 mm gate · f/2.8 | Nine blades, round ratio |
| [Scope 50](../examples/scope-50.lens.json) | 50 mm · 24.9 mm × 1.5 · f/2.8 | Eleven blades, 1.5 iris ratio |
| [Soft 32](../examples/soft-32.lens.json) | 32 mm · 24.9 mm gate · f/2.1 | Eight blades, 22.5° iris rotation |

### 01 / Keep a face still while the room moves

Start with **Orbit 50** on an unanimated perspective camera looking straight at a subject six meters away. Set the focus target before creating a **Dolly**. At frame 1 use **Remember framing**, **Key move** and **Key lens**.

At frame 49 move **Travel Z** three meters toward the subject (−3 in a meter-scale scene). Press **Match scale**, then key the move and lens. With the same horizontal gate the new focal length should be about 25 mm. Look at the edges of the room while you scrub. If the subject drifts in size between marks, refine the interpolation or solve and key an intermediate mark.

### 02 / Track a reflection across the glass

Load **Scope 50**. Set the subject as the target, then create **Orbit**. Key **Arc** at −12° and +12° two seconds apart. A 24.9 mm gate with 1.5× squeeze gives 37.35 mm effective width. Keep the output pixel aspect unchanged. Look at the distant lights as focus moves forward. The iris ratio controls their shape separately from the lens field.

Try **Optical effects → Streak & star → Blue streak** with a bright emitter. Reduce the strength until only the brightest practicals produce a streak. Watch for a line across an actor’s eyes.

### 03 / Protect the eyes and let the edges go

Load **Soft 32**. Put a face near the center with a detailed wall behind it. Choose **Edge falloff → Add edge falloff**. Start with **Blend** at 65%, **Clear radius** at 0.24 and **Blur per 1K** at 3.5. At 1920 pixels wide the blur setting corresponds to 6.72 pixels before the blend. Bypass the effect and compare the center and the corners. Increase the clear radius if the face crosses into softness.

The finish belongs to the scene and remains when you change lenses. Bypass it when comparing untreated glass.

## The six wipes

The [moving comparison](media/spectrum.webp) is a single 16.5-second camera move. Each treatment takes the original camera plate as input. New looks enter from the left. The demonstration uses animated compositor masks for the wipes. The stock button itself replaces the current stock.

| Order | Choose in Film stocks & print | Watch |
|---|---|---|
| 01 | Redscale XR | What happens to the blue points as the red channel takes over |
| 02 | Eastman Double-X · 5222 | Whether individual ribs still separate without hue |
| 03 | LomoChrome Turquoise | The change in the metal relative to the small lights |
| 04 | Harman Phoenix 200 | The warmth around the brightest reflection |
| 05 | LomoChrome Purple | Which reflections shift toward green |
| 06 | CineStill 800T | The bright light bleeding into the dark field |

For the last look start on a clean chain, add **Blue streak** with strength 0.93, then apply **CineStill 800T**. The other five use the stock alone. Swapping an existing stock keeps its position, so check node order. Leave the print slot empty for this comparison. To study a print separately, apply **Print → Kodak VISION · 2383** and toggle its eye.

## When a shot looks wrong

- **Panel missing** — Check that the extension is enabled, move the pointer inside a 3D Viewport and press **N**. Choose a perspective scene camera.
- **The viewport looks unchanged** — Inspect a composited render. Solid shading cannot show these finish layers. Check whether compositing is enabled, the layer is bypassed or a custom output bypasses the group.
- **The framing changes on a cut** — Check timeline camera markers, sensor fit, shift and the viewport’s local camera. Export each cut separately.
- **Two shots change together** — Check for shared camera data or a shared compositor. Use the separation buttons before adjusting sliders. A single camera object used by two scenes needs its own rig for independent movement.
- **Dark or transparent borders** — Disable distortion and motion layers one at a time and inspect the full frame. No automatic crop is applied.
- **Color changes twice** — Check the scene finish and downstream LUT. Start from an untreated image for a color-only transfer.

[Camera manual](../MANUAL.md) · [Complete library](CATALOG.md) · [Camera exchange](POST.md)

Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
