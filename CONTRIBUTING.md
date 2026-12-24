# Contributing to STAGES Lens Lab

Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027

Use the source folder in this repository. A standard Blender 5.2 installation supplies the runtime modules for users. Contributors can build the archive with Python 3.11 or later using `python3 build.py`. For automated checks, use a disposable development environment with Python 3.13, bpy 5.2.3, compatible NumPy, usd-core and Node.js. Run the checks from the repository root.

- `python tests/validate.py` checks rigs, lenses, gates, focus, saved glass, keyframes and camera interchange. It invokes Node.js for syntax checking and OpenUSD in a separate process for readback.
- `python tests/layers.py` checks the catalog, native graph wiring, layer replacement, bypass, removal and framing memory.
- `python tests/chart.py` checks synthetic chart response. Use an isolated Blender profile with no production scene.
- `python tests/audit.py` checks attribution, provenance, counts, portability and packaging.

All test scenes are disposable. Avoid modifying the startup file, enabling online access, opening someone else’s project or changing an installed production version while testing.

## Adding a lens

Use a stable unique family ID in lens_lab/library.json. Include the original manufacturer URL. Each entry is [focal_mm, widest_T, closest_focus_m, optional_zoom_end_mm]. Keep unverified focus information null. Record incompatible variants in your proposed change. Gate widths are defaults for the projection. Show any creative assumptions explicitly. Check a foreground subject and a distant object at both ends of a zoom.

## Adding a stock or effect

Add primary references to lens_lab/sources.json. Define new stock rows in stocks.py or effects in effects.py. Clearly identify which properties come from the source and which are authored. Keep the numeric identifiers of existing saved selections stable. Supply evidence for neutral gray, colored patches, highlight roll-off and motion where applicable. Preserve input dimensions. Avoid hidden exposure changes or unrequested crop and avoid unlicensed samples.

Please submit focused changes with a description of the intended picture, the tested Blender version and checks run. Keep feedback and code free of private media, machine paths, keys and customer information. Source contributions use GPL-3.0-or-later.
