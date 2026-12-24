[![STAGES Lens Lab • Cinema tools for Blender](docs/media/lens-lab.webp)](https://github.com/STAGES-AI/lens-lab/releases/download/v1.2.0/STAGES-Lens-Lab-Extended.mp4)

# STAGES Lens Lab

**Free for Blender 5.2+**  ·  **v1.2.0**  ·  Runs offline  ·  GPL-3.0-or-later

[**Download the Blender ZIP**](https://github.com/STAGES-AI/lens-lab/releases/download/v1.2.0/lens_lab-1.2.0.zip)  ·  [**Visual install guide**](docs/INSTALL.md)  ·  [Full catalog](docs/CATALOG.md)  ·  [First shot](#first-shot)  ·  [Camera manual](MANUAL.md)  ·  [Post workflows](docs/POST.md)  ·  [Support](#the-studios)

Hold a face the same size while the room stretches behind it. Let the corners of a 32 mm frame fall out of focus. Carry that same camera move into post.

Lens Lab puts camera rigs, lens controls and a film lab in Blender’s **N** sidebar. The rig stays editable in the scene. Open the compositor and you can follow the light through every layer.

## Watch the full catalog

[**▶ Download the 9:15 catalog film**](https://github.com/STAGES-AI/lens-lab/releases/download/v1.2.0/STAGES-Lens-Lab-Extended.mp4) · 1080p · 24 fps · Silent · 535 MiB

Watch full screen for the smallest labels. Start with six looks on one moving shot. Then pause on any comparison to see what changes when you switch formats, focal lengths or film profiles.

| Jump to | On screen |
|---|---|
| 00:10 | Six film wipes on the same camera move |
| 00:26.5 | 69 camera formats with a fixed 50 mm lens |
| 01:08.5 | 441 lens choices across 50 kits, with zooms at the wide end |
| 06:34 | 147 film, print and digital profiles on the same exposure |
| 09:02 | From Blender to post, followed by a Christmas greeting |

## Christmas showcase

[![Play the 40-second Christmas showcase with six moving film comparisons and a greeting for the open source community](docs/media/christmas.webp)](https://github.com/STAGES-AI/lens-lab/releases/download/v1.1.0/STAGES-Lens-Lab-Christmas.mp4)

[Download the Christmas film in 1080p](https://github.com/STAGES-AI/lens-lab/releases/download/v1.1.0/STAGES-Lens-Lab-Christmas.mp4) · 40 seconds · Silent · Version 1.1.0

## One move, six looks

These six looks are a short selection. In Blender, open **N → Lens Lab → Find camera, lens or film**. Search all [69 camera formats](docs/CATALOG.md#gates), [441 lens choices](docs/CATALOG.md#glass) and [147 film, print and digital profiles](docs/CATALOG.md#film-and-print). Selecting a result applies it to your scene.

Watch the white light on the right. As each wipe crosses the sculpture, the metal changes color, the reflections separate and the highlights spread. Both sides of each wipe come from the same camera exposure.

<p align="center">
  <a href="docs/media/spectrum.webp"><img src="docs/media/spectrum.webp" width="672" alt="A moving metal sculpture passes through six film treatments, revealed from left to right. Open the image to replay."></a>
</p>

| 01 · Redscale XR | 02 · Eastman Double-X 5222 | 03 · LomoChrome Turquoise |
|:---:|:---:|:---:|
| ![Warm copper and amber](docs/media/0085.webp) | ![Monochrome metal against black](docs/media/0142.webp) | ![Cool reflections and warm pin lights](docs/media/0199.webp) |
| **04 · Harman Phoenix 200** | **05 · LomoChrome Purple** | **06 · CineStill 800T** |
| ![Phoenix color response](docs/media/0256.webp) | ![Purple profile on polished metal](docs/media/0313.webp) | ![800T with Blue streak](docs/media/0370.webp) |

The stills follow the move in order. Only the last treatment adds **Blue streak**. [Rebuild these looks and try three camera setups →](docs/RECIPES.md)

## Install in Blender

[![Install from Disk in three steps. Open Edit and Preferences, select Add-ons, click the top-right down arrow and select lens_lab-1.2.0.zip.](docs/media/install-path.svg)](docs/INSTALL.md)

[**Follow the illustrated guide →**](docs/INSTALL.md) · [Download the ZIP](https://github.com/STAGES-AI/lens-lab/releases/download/v1.2.0/lens_lab-1.2.0.zip)

## First shot

1. Get **`lens_lab-1.2.0.zip`** from [Releases](https://github.com/STAGES-AI/lens-lab/releases). Keep it zipped. If you have a GitHub source archive instead, [build the installer](CONTRIBUTING.md).
2. In Blender open **Edit → Preferences → Add-ons → ⌄ → Install from Disk**. Choose the ZIP and enable **STAGES Lens Lab**.
3. In the **3D Viewport** press **N → Lens Lab**. Center a subject in a perspective camera. Under **Focus & iris**, enable **Depth of field** and set **Target** to your subject. Choose **Camera rig → Orbit**.
4. Choose **Spherical → 50 mm**. Set **Arc** to **0°** on frame 1 and press **Key move**. On frame 49 set **Arc** to **24°** and press **Key move** again. Scrub the two marks. At 24 fps they’re two seconds apart.
5. In **Film stocks & print** select **Motion picture → Eastman Double-X · 5222** and apply the stock. Render with compositing enabled to see the monochrome finish. Bypass the layer to compare.

### One position, two lenses

We held the orbit at frame 47 and switched lenses in the sidebar. Watch the space around the brass ring. The **32** engraved on the barrel belongs to the object in the scene. The camera settings are on the right.

| Spherical · 85 mm · 23.9° | Anamorphic · 50 mm · 1.5× · 41.0° |
|---|---|
| [![Blender rendered viewport with an 85 mm spherical lens on the Orbit rig](docs/media/orbit-85.webp)](docs/media/orbit-85.webp) | [![Same Blender scene with a 50 mm anamorphic lens and 1.5× squeeze](docs/media/scope-50.webp)](docs/media/scope-50.webp) |

Open either screenshot at full size. [See how to enable Lens Lab and try this comparison](docs/INSTALL.md).

<details>
<summary>Earlier panel view with camera handoff controls</summary>

![Inside Blender, the Lens Lab sidebar shows a 75 mm lens, a 2× squeeze and the camera handoff controls](docs/media/blender.webp)

</details>

## Inside the kit

| Department | Included | What you can change |
|---|---|---|
| Movement | Dolly, Orbit, Jib | Travel, arc, boom and head angles. Return to the original camera with **Source**. |
| Glass | 441 choices across 50 kits | 425 cinema references and 16 original starting points. Set focal length, iris, squeeze and focus. |
| Format | 69 sensor gates | Match field of view across gates or match subject size through a dolly move. |
| Film | 137 capture profiles, 2 prints, 8 digital studies | Set the color response, add grain and halation, then compare a print pass. |
| Optics | 45 presets plus edge falloff | Layer diffusion, distortion, streaks and bokeh. Bypass each treatment independently. |

[Browse the full catalog](docs/CATALOG.md) · [Read the manual](MANUAL.md) · [Check the references and modeling limits](RESEARCH.md)

Published focal lengths and sensor sizes anchor the camera model. The stock curves and optical treatments are our creative interpretations. A T-stop is a starting value for Blender’s f-number. A stock name describes a look, without a claim of spectral or laboratory accuracy.

![From set to post. The camera orbit travels as USD, JSX and JSON. A separate CUBE file carries color.](docs/media/post.webp)

## What travels with the shot

| Destination | Take this | Check first |
|---|---|---|
| Houdini Solaris or Resolve Fusion | `.usda` | Y up, meters, original frames. The projection already includes desqueeze. |
| After Effects | `.jsx` | The first sample starts at zero. The camera uses a centered gate. |
| DaVinci Resolve or another LUT host | `.cube` | Scene-linear Rec.709 RGB, 0–1. Grain, glow and blur stay in the image pipeline. |
| Custom pipeline | `.json` | Camera matrices, lens, focus, shutter, color settings and finish description. |
| Another Blender artist | `.lens.json` | Transfer glass settings while keeping the receiving camera’s focus and rig. |

[Camera math, sample timing and import instructions](docs/POST.md) · [Test coverage and limitations](docs/TESTING.md) · [Contribute](CONTRIBUTING.md)

## The studios

**Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027**

**[STAGES AI, LLC](https://github.com/STAGES-AI)** develops creative tools for filmmakers. For Lens Lab questions write to [contact@stages-ai.io](mailto:contact@stages-ai.io) or [report a bug](https://github.com/STAGES-AI/lens-lab/issues/new).

**[NAKID™ PICTURES, LLC](https://nakid.pictures/about/)** is Dustin Hollywood’s film and art studio, working across narrative film, visual effects and immersive projects. For productions, press and collaborations write to [contact@nakid.pictures](mailto:contact@nakid.pictures).

### License

Use Lens Lab for free in personal and commercial work. The [GPL-3.0-or-later license](LICENSE) covers the extension. You can study, change and redistribute it under those terms. Your renders remain yours. The studios reserve their logos, branding and showcase media separately. [Read the media and brand terms](BRANDING.md).
