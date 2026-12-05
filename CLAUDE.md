# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this project is

This project plans permanent eave lighting for a two-storey house in Ottawa, ON, using two owner-supplied eufy Permanent Outdoor Lights S4 kits (200 ft each). It is not a software product. The outputs are:

- `lighting-estimate.md`: estimates for the owner, including pricing.
- `Installation-Instructions-A-with-half-round-dormer.pdf` and `Installation-Instructions-B-eaves-only.pdf`: instructions for the installers. **These must never contain pricing.**
- `mockups/*.jpg`: dusk renders of the lights on the house photos.

There is no git repository, build system or test suite.

## Commands

```bash
# 1. HEIC originals -> JPG (only needed if photos change)
for f in IMG_*.HEIC; do convert "$f" -auto-orient -resize 1600x1600 "photos/${f%.HEIC}.jpg"; done

# 2. Render all mockups (Option A files have no suffix, Option B files are *_noarch_*)
python3 mockups/render.py photos mockups

# 3. Build both installer PDFs (writes install-pdf/option-*.html, then prints them with headless Chrome)
python3 build_instructions.py

# Preview PDF pages for visual checks
pdftoppm -r 40 -png Installation-Instructions-A-with-half-round-dormer.pdf /path/to/scratch/pa
```

- Tools available: Python 3 with Pillow and numpy, ImageMagick `convert`, `google-chrome`, and poppler (`pdftoppm`, `pdftotext`, `pdfinfo`).
- **Not** installed: reportlab, weasyprint, pip and pillow-heif. That is why PDFs are built as HTML and printed with Chrome.
- After changing either script, render the PDF pages to PNG and look at them. Layout problems (page overflow, overlapping labels) only show up visually.

## How the pieces fit together

**Traced photo coordinates are shared by two files.** Roofline polylines are in pixel coordinates of the 1600×1200 JPGs in `photos/`. They are duplicated in two places:
- `mockups/render.py` `runs()`: draws the light pods.
- `build_instructions.py` `markups()`: draws the coloured section overlays with IDs on the daytime photos.

If you change a traced line, change it in both. The `ARCH` half-ellipse for the dormer is defined in both files.

**Options A and B** are driven by one flag. `build(a)` in `build_instructions.py` and `runs(option)` in `render.py` switch between them:
- **A** includes the half-round dormer (`U-A`). Kit 1 has a planned end at the pool-side rear corner: `U-R2` (about 18 ft) is unlit by design (grey dashed), leaving about 10 ft of slack. Kit 1 is about 190 ft.
- **B** is eaves only.

The garage side and pool side mockups are the same in both options. Only the `IMG_7958` and `IMG_7961` images get `_noarch` variants.

**`plan_svg()`** draws a schematic roof plan in feet × 8 px, not to scale. Its geometry is hand-placed to match the section IDs; it is not derived from the photo coordinates.

## Domain facts the plan depends on

- **Elevations:** the aerial image is north-up.
  - Front = north: porch, half-round dormer, and the one-storey wing's front.
  - Garage side = east.
  - Rear = south: power point P, AC unit, gas meter.
  - Pool side = west: the wing's long side, `IMG_7960`.
- **Photo map:**
  - `IMG_7958`: front.
  - `IMG_7959`: garage side.
  - `IMG_7960`: pool side of the wing (not a rear sunroom).
  - `IMG_7961`: rear, with the bump-out.
- **eufy S4 limits:**
  - 200 ft of strip per controller.
  - No Y-splits: each kit is one continuous run.
  - Extension cable under 30 ft per kit.
  - Strip plus extension no more than 232 ft.
  - The strip can be cut.
  - 144 pods per 200 ft, about 0.72 per ft.
  - The Amazon listing returned 503; specs came from anker.com/ca.
- **Section IDs:**
  - Kit 1 (orange, upper): `U-R1 → U-E → U-F (→ U-A) → U-W → U-R2`, counter-clockwise from above, starting at P.
  - Kit 2 (blue, lower): `L-R → L-W → L-F → J (jumper cable) → L-P`. L-P is a full gable triangle: the full fascia, then about 5 ft of hidden strip under the porch soffit, then the left rake, the peak and the right rake, where Kit 2 ends. A closed triangle cannot be traced in one pass without doubling back.
  - J (a mid-run extension cable) needs an S4 splicer pair. The splicers were sold out on eufy Canada.
  - `G` = garage canopy, not in scope.
- **Footage estimates** (about ±10%, scaled from the parked car, the 16 ft garage door and the 6 ft patio door):
  - Upper: about 188 ft.
  - Dormer: about 20 ft.
  - Lower: about 122 ft of strip (about 117 ft visible), leaving about 78 ft spare. The garage canopy is unreachable within the 30 ft extension limit.
- **Known inconsistency:** `lighting-estimate.md` is out of date: it has the older lower-level figures and the old "Kit 1 runs out" plan. The PDFs are the source of truth.
