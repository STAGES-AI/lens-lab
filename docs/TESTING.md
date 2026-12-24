[STAGES Lens Lab](../README.md) / Verification

# Version 1.2.0

**Minimum declared Blender version** 5.2.0. **Tested locally** on macOS with Blender 5.2.3 LTS, Python 3.13, NumPy 2.3.4 and OpenUSD 26.11.

| Check | Observed result |
|---|---|
| Installer | Blender’s extension CLI validated the manifest and installed the ZIP in an empty extension directory. The installed module registered, created an orbit rig, loaded all three example presets, added edge falloff and unregistered. |
| [Catalog search](../tests/finder.py) | Applied 657 entries through the search operator, checked the resulting camera or compositor layer, and preserved output size and playhead. |
| [Camera tests](../tests/validate.py) | Three rigs, 441 lens choices, 69 gates, focus marks, keyframes, shared camera isolation, off-axis shifts and non-square pixels exercised. |
| [Camera transfer](../tests/check_usd.py) | OpenUSD read back 29 sampled poses including transforms, aperture, offsets, focal length and focus. JSON round trip and JSX syntax passed. |
| [Layer tests](../tests/layers.py) | All 147 profile entries exercised. All 45 effects added, bypassed and removed. Shared node trees isolated. The 33³ LUT check covered RGB order and color response. |
| [CPU chart](../tests/chart.py) | 512 × 256 synthetic plate. All 147 profiles sampled at ten points each. Maximum absolute RGB error against the implemented response was 5.92 × 10⁻⁷. All 45 effects changed RGB. Seven aperture responses were distinct in the tested patch. Grain varied over time and repeated on the same frame. |
| [Distribution audit](../tests/audit.py) | 18 expected ZIP members. Source and offline documentation matched, including attribution and license. Website media stays outside the installer. |

These results measure implementation behavior. They do not certify a match to a physical lens or emulsion. The test suite does not establish Windows, Linux, other Blender versions, GPU compositor parity or successful native imports in Houdini, After Effects, Fusion or Resolve. Check destination imagery and timing on your own shot.

## Reproduce

Use the [development setup](../CONTRIBUTING.md) in an isolated environment. Run from the repository root.

```sh
python3 build.py
python3 tests/audit.py
python3 tests/finder.py
python3 tests/validate.py
python3 tests/layers.py
python3 tests/chart.py
```

If an issue survives in an empty scene, [file a report](https://github.com/STAGES-AI/lens-lab/issues/new) with Blender and extension versions, operating system, render engine, compositor device and steps to reproduce. Mention the expected and observed picture. Share only a minimal example you have permission to distribute.

Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
