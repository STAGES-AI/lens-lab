[STAGES Lens Lab](../README.md) / Installation

# From ZIP to first shot

**[Download lens_lab-1.2.0.zip](https://github.com/STAGES-AI/lens-lab/releases/download/v1.2.0/lens_lab-1.2.0.zip)** · Blender 5.2+ · Free · Works offline

## 1 · Keep the ZIP closed

On the [release page](https://github.com/STAGES-AI/lens-lab/releases/tag/v1.2.0), choose **lens_lab-1.2.0.zip** under **Assets**. Leave it compressed. The two archives labeled **Source code** are for developers. If your browser expands downloads automatically, keep the original ZIP or download it with automatic expansion turned off.

## 2 · Install from Disk

Open **Edit → Preferences → Add-ons**. Click the small **⌄** at the upper right of the Add-ons pane, beside the filter controls. Choose **Install from Disk…**. Select the ZIP and confirm **Install from Disk**. If Blender asks whether to enable the add-on, leave that option checked.

![Three illustrated steps. Choose Add-ons in Blender Preferences, open the down-arrow menu and choose Install from Disk, then select lens_lab-1.2.0.zip.](media/install-path.svg)

The same command is available in the **Get Extensions** menu. Either route installs the same file. You only need to do this once.

## 3 · Check the box

Search for **STAGES Lens Lab** under **Add-ons**. A check beside the name means the extension is enabled. If it is empty, click it. If automatic preference saving is off, click **Save Preferences**.

![Blender 5.2.3 with the Add-ons section selected and a checked box beside STAGES Lens Lab. The small down arrow is at the upper right of this pane.](media/enabled.webp)

*These full-window screenshots use Blender 5.2.3 on macOS. Preferences is displayed inside the workspace here. It may open in a separate window on your machine.*

## 4 · Find the panel and try an orbit

Return to the **3D Viewport**. Hover the pointer over the scene, press **N** if the sidebar is closed, then select the vertical **Lens Lab** tab on the right.

1. Choose a perspective scene camera. Click the camera icon beside its name to see through it. If your scene has no camera, add one with **Shift+A → Camera** and assign it in **Scene Properties → Camera**.
2. Aim the camera so the subject’s origin sits on the optical axis. In **Focus & iris**, enable **Depth of field** and set **Target** to your subject.
3. Choose **Camera rig → Orbit**. The pivot is set on the camera axis at the current focus depth when you create the rig. Changing focus later leaves that pivot in place.
4. Under **Kit**, choose **Spherical** and click **85**. Change **Arc** to move around the pivot. The lens barrel in these images is the object being photographed.

If you choose **Orbit** with no scene camera, Lens Lab creates a camera with a default pivot six meters ahead. It won’t automatically orbit your selected object.

![Full Blender window at frame 47 with Lens Lab open, the 85 mm spherical setting highlighted and the orbit and depth of field controls visible.](media/orbit-85.webp)

## 5 · Compare two lenses at the same frame

Leave the playhead where it is. Click **Find camera, lens or film** and search for **Anamorphic 50**. Choose **Lens / Anamorphic / 50 mm**. The panel now shows **1.5×** squeeze. In the example below the horizontal field changes from **23.9° to 41.0°**. The orbit angle and frame stay fixed.

![Same subject and camera position at frame 47 with the 50 mm anamorphic lens and 1.5× squeeze selected. More space is visible around the subject.](media/scope-50.webp)

Both images show the rendered viewport. The demonstration scene is separate from the installer. Click either image for the full-size view.

## 6 · Try a film treatment

Search for **Double-X** and choose **Eastman Double-X · 5222**. Render with compositing enabled. Switch to **Film stocks & print** and bypass the stock layer to compare. Compare the lit edge on the right in these two stills from the moving showcase.

| Redscale XR | Eastman Double-X · 5222 |
|---|---|
| ![Copper reflections](media/0085.webp) | ![Monochrome highlights](media/0142.webp) |

[Recreate all six showcase looks](RECIPES.md) · [Explore the library](CATALOG.md) · [Animate your camera](../MANUAL.md) · [Move to post](POST.md)

## If something is missing

| What you see | What to check |
|---|---|
| Blender rejects the ZIP | Check **Help → About Blender** for 5.2 or later. Choose the release asset named above. |
| Lens Lab is enabled but the tab is missing | Place the pointer in a **3D Viewport** before pressing **N**. Expand the right edge or scroll the sidebar tabs. |
| Only the rig buttons appear | Set a perspective scene camera or create a rig. The search appears once a perspective camera is active. |
| The kit changes but the image stays put | Use the camera button to enter the scene camera view. Check for a different local camera or a timeline camera marker. |
| Film changes are invisible in Solid shading | Check the composited render. A stock or glow lives in the compositor. |

[Report a problem](https://github.com/STAGES-AI/lens-lab/issues/new) with your Blender version, OS, render engine and steps. Please keep client footage and private paths out of screenshots.

Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
