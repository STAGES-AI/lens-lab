# Optical references and modeling decisions

Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027

The add-on is a library of starting points. Actual lens copies, focus settings, camera filtration, film development and scanning affect the picture. No reference photograph was used to fit or validate a physical reproduction.

## Lens data

Each family in [library.json](lens_lab/library.json) contains its source URL. The numbers are focal length in millimeters, nominal maximum transmission aperture, sensor-plane close focus in meters and a fourth number for the long end of a zoom. The lookup preserves variants where the focal number identifies the lens. When a product lists multiple versions at the same focal length the library selects one working variant. Examples include the T2.3 35 mm C Series and T2 75 mm H Series. Ambiguous and unsupported values are left blank. A shared number does not mean that two lenses have the same transfer function. Some lines are historical.

- [ARRI Signature](https://www.arri.com/en/cine-lenses/signature-lenses/signature-primes-zooms/signature-primes/technical-data-signature-prime) distinguishes sensor-plane and front-element focus distances. The library uses the former.
- [Cooke anamorphic S35](https://cookeoptics.com/wp-content/uploads/2022/10/COOKE_Anamorphic-i-S35_Specification_030623.pdf) documents focal-specific apertures. The macro and long lenses do not all share the aperture of the standard lenses.
- [ZEISS Supreme Prime](https://www.zeiss.com/photonics-and-optics/en/cinematography/lenses/supreme-prime-lenses.html), [Leitz Thalia](https://www.leitz-cine.com/product/thalia), [Panavision Ultra Vista](https://www.panavision.com/camera-and-optics/optics/product-detail/uv-ultra-vista) and [Atlas Mercury](https://atlaslensco.com/products/mercury-series-anamorphic-lenses) inform lens geometry and aspect choices. The largest sensor sizes are format options. Lens coverage is not guaranteed.
- The [OpenUSD camera model](https://openusd.org/release/api/class_usd_geom_camera.html) specifies tenths of a scene unit for aperture and focal length. At one meter per stage unit this means dividing millimeters by 100. Blender view-frame corners determine the active gate. The world transform converts Z-up coordinates to Y-up before transposition.
- For applications see [Solaris](https://www.sidefx.com/products/houdini/solaris/), [Fusion USD tools](https://documents.blackmagicdesign.com/SupportNotes/DaVinci_Resolve_18.5_New_Features_Guide.pdf#page=28) and the [After Effects property reference](https://ae-scripting.docsforadobe.dev/matchnames/layer/cameralayer/). The host may interpret the gate or blur differently.

## Film response

[Camera negatives and reversal stocks](https://www.kodak.com/en/motion/products/camera-films/), [print film](https://www.kodak.com/en/motion/product/post/print-films/vision-color-2383-3383/), [CineStill](https://cinestillfilm.com/blogs/news/cinestill-film-stock-primer), [Ilford](https://www.ilfordphoto.com/choosing-your-first-ilford-film/) and [Fujifilm](https://www.fujifilm.com/us/en/business/professional-photography/film/velvia-50) supply names, ratings and general response descriptions. Use the per-profile source button for other families. EI denotes an exposure index. A number in a film name need not be an ISO rating.

The model applies a channel matrix, blends around Rec.709 luminance, changes white balance and exposure, then applies a power curve about 18% gray. A rational shoulder maps that intermediate value p to p × (1 + 0.18 k) / (1 + k p). A lift and mix complete the color response. The node version adds brightness-dependent frame-seeded grain and colored spill from thresholded highlights. The LUT runs the non-spatial portion of the same function. Film controls are creative, not extracted densitometric curves. The model omits spectral interactions, chemistry, camera response and scanner characterization.

## Effects

The effects use editable Blender nodes. [Glare](https://docs.blender.org/manual/en/5.2/compositing/types/filter/glare.html), [streak filter references](https://schneiderkreuznach.com/en/cine-optics/filters/cine-filters/streak) and [diffusion filters](https://tiffen.com/products/4-x-4-black-pro-mist-filter) inform the categories. Reference links describe the family or related technique, not exact filter measurements. The radial falloff uses normalized image coordinates with a smooth transition. Blur weights are adjustable. A spatial effect cannot be carried by a three-dimensional color lookup table alone.
