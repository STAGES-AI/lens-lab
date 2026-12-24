[STAGES Lens Lab](../README.md) / Post department

# Send a shot to another application

Decide whether the receiving artist needs a camera, a color transform or the finished picture. Each has a separate path. For exact spatial effects such as streaks and grain, render the approved composite in Blender and supply a scene-linear sequence with its color settings.

## Export one camera

1. Select the scene camera and set the scene or preview range. Include any handles requested by editorial. Confirm resolution percentage, frame rate, sensor fit, shifts and pixel aspect.
2. Use **Handoff → Export camera package**. Choose **1**, **2** or **4** samples per frame. Four captures intermediate poses at quarter frames. It does not change the delivery rate.
3. Choose a filename such as `Orbit.json`. The exporter creates an `Orbit` folder with `Orbit.usda`, `Orbit.jsx` and `Orbit.json`. If the folder is taken it selects a new suffix. Keep all three together.
4. Inspect `warnings` in the JSON. Export the next camera separately. Marker cuts do not change the camera being sampled. Evaluation can run frame handlers and simulations. The exporter restores the initial camera and playhead.

### Sample math

A range from 101 to 108 inclusive has eight picture frames. At four samples per frame it records **29 poses** from 101.00 through 108.00. The count is `(end − start) × samples_per_frame + 1`. There are no subframes after the last frame. The composition duration is `(end − start + 1) / fps`. Preserve fractional rates from `fps_numerator / fps_base`.

### Houdini Solaris and Resolve Fusion

Reference the USDA in a Solaris Reference LOP or a Fusion USD loader. Inspect **/Camera**. Match the source raster, time codes and pixel aspect from JSON. Check a near point and a distant edge on the first, middle and last frames.

The stage is Y-up with meters per unit set to one. The world conversion takes Blender XYZ into X, Z, −Y. Focal length and aperture in USD camera schema units are the millimeter values divided by 100 on this stage. Focus stays in meters. Aperture offsets preserve shift. The effective gate already represents the desqueezed field.

### After Effects

Inspect the generated script, then choose **File → Scripts → Run Script File**. The script creates a composition and camera with sample zero at comp time zero. Align it to editorial using the source start. The coordinate conversion uses 100 pixels per meter, the comp center as origin and XYZ rotation channels. Check for angle flips, especially across large rolls.

The camera uses a centered gate. The exporter flags nonzero shift. Compare offset shots against the USDA or JSON and verify aperture, depth of field and non-square pixels in the destination before relying on the match.

### Resolve color

Apply the desired stock or print in Blender. Choose **Export color LUT** in **Film stocks & print**. Pick a 33³ or 65³ grid. Apply the CUBE on an untreated plate using scene-linear Rec.709 primaries with input from 0 to 1. Establish that working space before the LUT and apply the viewing transform afterward.

The LUT samples enabled stock and print color operations in chain order. It cannot encode a neighborhood, time or a depth plane. Grain, glow, blur, masks, arbitrary rewiring and HDR values above the domain need separate handling. Compare a neutral patch, colored surfaces and a highlight before using the transform across a sequence.

## Camera math and JSON

The format identifier is `lens-lab/1`. Each entry of `frames` has a source-frame time. `world_m` stores a right-handed Z-up matrix in rows, operating on column vectors. Translation is in meters. Local −Z looks through the lens and +Y points up.

| Field | Interpretation |
|---|---|
| `resolution`, `pixel_aspect` | Output dimensions after resolution percentage and horizontal-to-vertical pixel ratio |
| `focal_mm`, `sensor_mm` | Focal length and Blender sensor settings |
| `aperture_mm`, `offset_mm` | Active frame dimensions and offsets from the evaluated projection |
| `focus_m`, `f_stop`, `blades`, `bokeh_ratio` | Axial focus distance, geometric iris setting, blade count and aperture ratio |
| `color`, `finish`, `warnings` | Viewing context, scope and shot-specific caveats |

For a centered horizontal gate of width **w** and focal length **f**, horizontal field of view is **2 atan(w / 2f)**. The panel evaluates the actual frame corners for shifted lenses. Matching field keeps **f / w** constant. Matching subject size also multiplies the new focal length by **new axial distance / stored axial distance**. Both are single adjustments. Key the result.

[Implementation](../lens_lab/bridge.py) · [Verified coverage](TESTING.md) · [Troubleshooting](RECIPES.md#when-a-shot-looks-wrong)

Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
