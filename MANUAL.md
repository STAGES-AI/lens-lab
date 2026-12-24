# STAGES Lens Lab

**Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027**

Build a camera move, fit a lens, and carry the shot into post. This independent Blender 5.2 extension works offline. The rig and the compositor groups are ordinary Blender data, so another artist can open a saved scene and inspect how the shot works.

**Blender 5.2+ · Extension 1.2.0 · Free for personal and commercial work**

Get the installable `lens_lab-1.2.0.zip` from [STAGES Lens Lab releases](https://github.com/STAGES-AI/lens-lab/releases). GitHub's automatically generated source archives have a different layout. If you work from source, run `python3 build.py` in the project root.

## First shot

1. Install the ZIP through **Edit → Preferences → Get Extensions → menu → Install from Disk**. Leave the ZIP compressed. Enable **STAGES Lens Lab**.
2. In the 3D Viewport press **N** and select **Lens Lab**. The camera at the top is the scene camera. The camera button toggles its view. If there is no camera, start with **Orbit**.
3. Choose **Camera rig → Dolly**, **Orbit** or **Jib** to create a new camera at the current pose. The original camera keeps its keys. The new rig starts at this one evaluated pose. It does not copy the old animation. **Source** switches back. Camera markers can override the active camera on a cut.
4. Choose a kit and click a focal length. Under **Format & sources** choose a film gate, or leave **Lens default** selected. **Apply gate** changes the camera, leaving the output raster and pixel aspect alone. A different gate changes the framing. The full sensor reference height may differ from the active height implied by your render aspect.
5. Focus on a subject using **Target**, set a distance manually or use **Mark focus** for a fixed world-space marker. **Release** keeps the current axial focus distance and leaves the marker in the scene. Use **Key lens** and **Key move** at two frames, then scrub. Animate a focus object separately if using one.
6. For the soft 32 mm look, choose **Soft edge → 32 mm**, then **Edge falloff → Add edge falloff**. Start at 65% and adjust the clear radius and blur per 1,000 pixels of width. This is an independent field-softness study. It is not a measured replica of a named lens.
7. In **Optical effects** add the desired layers. Then apply one **Film stocks & print** profile, followed by an optional print. Each layer is scene-wide. A lens switch or camera cut does not turn off an existing composite. Review the order and bypass any treatment already baked into the input.

## Search the entire kit

With a perspective camera active, click **Find camera, lens or film** in the Lens Lab sidebar. Search for a model, focal length or emulsion. Choosing a result applies it immediately. Escape cancels the search. Undo restores the previous choice.

A camera entry changes the sensor gate at the current focal length. A lens takes the selected format into account. Stocks and digital studies replace the stock layer. Print looks have a separate slot. For a neutral comparison, bypass a previously applied print or optical effect before comparing stocks.

## Try a dolly zoom

Mark focus on an object in front of the camera. Press **Framing memory → Remember framing**. Key the movement and lens. Move forward several frames and change the dolly travel. **Match scale** solves a new focal length from the new axial depth, the stored depth and the active horizontal gate. Key both controls. The subject stays the same size at the marks while its background changes perspective. Between the marks, refine the curves as necessary.

**Match field** solves the horizontal field of view after a sensor swap. It uses the stored focal length divided by the effective gate width. It does not move the camera. Keep the same aspect and shift for a full frame match. Both operations are one-shot adjustments with no persistent script driver.

## What is measured

| Library | Coverage | Meaning |
| --- | ---: | --- |
| Cinema references | 425 choices in 46 families | Published focal lengths, zoom endpoints and widest T-stops. 410 entries also show close focus. |
| Original starter kit | 16 choices | Clean, spherical, anamorphic and soft-edge studies. |
| Camera gates | 69 | Active sensor dimensions for selected recording modes. Camera electronics and color science are outside this model. |
| Film and print | 139 | 137 capture profiles and two print responses. Each has an editable RGB interpretation. |
| Digital studies | 8 | Separate looks inspired by digital rendering modes. |
| Optical library | 45 presets | Multiple tunings across diffusion, glare, streaks, stars, field shading, color separation, bokeh, blur and detail. Several use the same underlying renderer operation. |

The 15 zoom choices start at the wide end. Change **Focal length** within the listed range. A prime can be adjusted beyond its marked focal length. When adjusting the mount operation between marks, the nearest listed lens provides the starting values. The panel warns when the focal is off mark or a manual focus distance falls below a published minimum. These are references, not movement restrictions.

Use **Lens presets** to exchange a custom .lens.json file with another Blender artist. It keeps the glass settings while respecting the recipient’s framing offsets, focus and rig. Applying a kit changes the optics of the scene camera. If preserving this camera is important, create a new rig first. Existing keys may reassert themselves on a frame change.

## Camera handoff

**Handoff → Export camera package** writes a new folder beside the chosen filename. Existing folder names get a new suffix. Choose the scene or preview range and one, two or four samples per frame. The same camera is pinned across the range even if the timeline has cuts. Choose each camera and its range separately. Frame stepping can evaluate scene handlers and simulations. The playhead and initial camera are restored afterward.

| File | Destination | Interpretation |
| --- | --- | --- |
| .usda | Houdini Solaris, Resolve Fusion, OpenUSD | Import /Camera with a Reference LOP or Fusion uLoader. Choose the camera for rendering. Match resolution, pixel aspect and timecode origin from JSON. Y up, meters, original source frames. |
| .jsx | After Effects | Run via **File → Scripts → Run Script File** to create a comp and camera. Blender’s first exported frame becomes comp time zero. 100 px per meter. AE uses a centered gate. Nonzero lens shift is warned about. Confirm DOF, aperture, rotation and nonsquare pixel handling in your version. |
| .json | Any pipeline | Includes scene metadata, source URLs, per-sample Blender Z-up matrices, projection, shift, focus, shutter and a description of the linked finish stack. Blender world matrices are stored by row and operate on column vectors. |
| .cube | Resolve, other LUT hosts | Separate **Export color LUT** control. Current stock and print tone and color in chain order, 33³ or 65³. Scene-linear Rec.709 primaries, 0–1 input. No display conversion. |

The USD file encodes the evaluated projection, including the desqueezed field of view. Avoid a second desqueeze. AE and USD transfer camera data. Neither reconstructs the Blender compositor. Match destination unit scale and render aperture before comparing. No clip, edit or camera animation is uploaded.

For a finishing pass, use the LUT on an untreated plate in its stated working space. It is a bounded approximation. Values outside its domain, display transforms, grain, halation, masks, local effects, custom rewiring and time-varying controls need separate handling. Preserve highlights above 1.0 using the original scene-linear composite. To carry the exact spatial treatment, render the approved result once to a scene-linear image sequence. Do not apply its look twice.

## Model and limits

The reference tables link to manufacturers. A T-stop measures transmission. Blender uses a geometric f-number for depth of field. Lens Lab uses the T number as a convenient adjustable starting value, with no claim that the f-number or exposure is identical. Sensor choice, iris blade defaults, ellipse shape, aberrations and field response are modeling decisions. Horizontal anamorphic coverage uses physical gate width times squeeze. Aperture ratio is a separate control. This does not reconstruct a glass prescription, image circle, measured distortion, breathing, flare pattern or vintage sample variation.

Stock names and ratings are reference information. The numeric curves are original artistic interpretations for linear Rec.709 RGB. They do not claim a chemical, spectral or laboratory match. No manufacturer LUTs, film scans, logos or commercial plug-in assets are included. Tungsten and daylight labels describe the source emulsion. They do not rebalance the scene or set exposure. Extended-red and ortho studies use RGB weights and cannot record invisible wavelengths.

**Grain** varies with frame and signal. **Halation** is highlight bleed. The stock operator replaces the current stock in its existing position. Print is a second slot. Effects are appended to the final output in the order added. Use the eye to bypass a layer and × to remove it. Edge falloff has a separate bypass. Keep the compositor active. Keep the first color output connected. Lens Lab operators separate shared camera data and scene compositors as needed. Native sliders edit linked data directly. Use **Separate camera data** or **Separate scene finish** first for independent adjustments. If two scenes use the very same camera object, create a separate rig first. Custom node routing can change the result. Bokeh effects process the full image. For depth-selective focus, use the native camera. Distortion and motion can reveal the edges of a frame. No automatic zoom or crop is added. Optical and stock effects are designed for finished RGB plates. Test partially transparent edges before using them on isolated elements.

## Sources and development

The [lens and sensor library](lens_lab/library.json) and [film and effects bibliography](lens_lab/sources.json) live in the add-on and can be inspected offline. The panel opens the associated sources only on request. See [research notes](RESEARCH.md), [contributing](CONTRIBUTING.md) and the [GPL-3.0-or-later license](LICENSE). Manufacturer names identify the references. This project is independent of those manufacturers.

## Get help

[Report a reproducible problem](https://github.com/STAGES-AI/lens-lab/issues/new) with the Blender version, operating system, active camera, exact settings and steps in an empty scene. Remove private project data. For product questions contact [STAGES AI, LLC](mailto:contact@stages-ai.io). For film work and collaborations contact [NAKID™ PICTURES, LLC](mailto:contact@nakid.pictures).
