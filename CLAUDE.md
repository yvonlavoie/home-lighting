# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this project is

This project plans permanent eave lighting for a two-storey house in Ottawa, ON, using two owner-supplied eufy Permanent Outdoor Lights S4 kits (200 ft each). It is not a software product. The outputs are:

- `lighting-estimate.md`: estimates for the owner, including pricing.
- `dist/Installation-Instructions-A-with-half-round-dormer.pdf` and `dist/Installation-Instructions-B-eaves-only.pdf`: instructions for the installers. **These must never contain pricing.**
- `mockups/*.jpg`: dusk renders of the lights on the house photos.
- `dist/Shopping-List-A-with-half-round-dormer.pdf` (built by `src/build_shopping_list.py`): the owner's list of equipment to buy for Option A, with Amazon.ca links and estimated prices. It is owner-only, like `lighting-estimate.md`.

There is no git repository, build system or test suite.

## Commands

```bash
# 1. HEIC originals -> JPG (only needed if photos change)
for f in photos/IMG_*.HEIC; do convert "$f" -auto-orient -resize 1600x1600 "${f%.HEIC}.jpg"; done

# 2. Render all mockups (Option A files have no suffix, Option B files are *_noarch_*)
python3 src/render.py photos mockups

# 3. Build both installer PDFs (writes install-pdf/option-*.html, then prints them to dist/ with headless Chrome)
python3 src/build_instructions.py

# Preview PDF pages for visual checks
pdftoppm -r 40 -png dist/Installation-Instructions-A-with-half-round-dormer.pdf /path/to/scratch/pa
```

- Tools available: Python 3 with Pillow and numpy, ImageMagick `convert`, `google-chrome`, and poppler (`pdftoppm`, `pdftotext`, `pdfinfo`).
- **Not** installed: reportlab, weasyprint, pip and pillow-heif. That is why PDFs are built as HTML and printed with Chrome.
- After changing either script, render the PDF pages to PNG and look at them. Layout problems (page overflow, overlapping labels) only show up visually.

## How the pieces fit together

**Traced photo coordinates are shared by two files.** Roofline polylines are in pixel coordinates of the 1600×1200 JPGs in `photos/`. They are duplicated in two places:
- `src/render.py` `runs()`: draws the light pods.
- `src/build_instructions.py` `markups()`: draws the coloured section overlays with IDs on the daytime photos.

If you change a traced line, change it in both. The `ARCH` half-ellipse for the dormer is defined in both files.

**Options A and B** are driven by one flag. `build(a)` in `src/build_instructions.py` and `runs(option)` in `src/render.py` switch between them:
- **A** includes the half-round dormer (`U-A`) and lights the full upper loop, including `U-R2`. Kit 1 is about 183 ft, about 17 ft of slack. If the on-site total is over 200 ft, the fallback in the PDF is to end Kit 1 at the pool-side rear corner and leave `U-R2` unlit (never partly lit).
- **B** is eaves only. Kit 1 is about 165 ft, about 35 ft of slack.
- Until 2026-12-05, Option A had a planned end with `U-R2` unlit, because the old footage estimates put Kit 1 at about 208 ft. The owner chose to light `U-R2` once the remeasurement showed it fits.

Only the front (`IMG_7958`) differs between options. `IMG_7961` still gets a `_noarch` variant, but it is now identical to Option A's.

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
  - `photos/house-overview.png`: overhead close-up, north up, about 0.19 ft/px. The house is rotated about 8.5° in the frame.
  - `photos/GoogleMaps-overhead.png`: wider view of the same Google imagery at half that zoom (about 0.39 ft/px). It adds the street and neighbouring cars as scale checks.
- **eufy S4 limits:**
  - 200 ft of strip per controller.
  - No Y-splits: each kit is one continuous run.
  - Extension cable under 30 ft per kit.
  - Strip plus extension no more than 232 ft.
  - The strip can be cut.
  - 144 pods per 200 ft, about 0.72 per ft.
  - Amazon.ca returns 503 to automated fetches, so the shopping list uses Amazon.ca search links and labels each price with its source. Specs came from anker.com/ca and eufy.com.
  - eufy recommends its Driver Module (T8C01121, about US$29.99) for any S4 run over 150 ft. That applies to Kit 1 (about 183 ft in Option A) but not Kit 2. It is not confirmed whether the 200 ft kit already includes one. The owner chose to make it **optional** in Option A: buy it, keep it sealed, and the installers fit it only if the bench test (step 4.2) shows the far end of Kit 1 is dimmer; otherwise it is returned unopened. Option B does not mention it.
  - A November 2025 review lists, in each 200 ft kit, one 12 ft extension cable and a splicing module. Not confirmed by eufy.
- **Section IDs:**
  - Kit 1 (orange, upper): `U-R1 → U-E → U-F (→ U-A) → U-W → U-R2`, counter-clockwise from above, starting at P.
  - Kit 2 (blue, lower): `L-R → L-W → L-F → J (jumper cable) → L-P`. L-P is a full gable triangle: the full fascia, then about 5 ft of hidden strip under the porch soffit, then the left rake, the peak and the right rake, where Kit 2 ends. A closed triangle cannot be traced in one pass without doubling back.
  - J (a mid-run extension cable) needs an S4 splicer pair. The splicers were sold out on eufy Canada.
  - `G` = garage canopy, not in scope.
- **Footage estimates** (about ±10%), remeasured 2026-12-05 from the overhead images. Scale is about 0.19 ft/px in `photos/house-overview.png`, and three references agree: the parked SUV (about 81 px), the wing's west eave matched to the 6 ft patio door, and the garage-side wall matched to the 16 ft garage door.
  - Field check, 2026-12-05: the owner taped the bump-out's rear wall (part of U-R1) at about 21 ft 4 in. Adding about 1–1.5 ft of overhang at each end gives an eave of about 23.3–24.3 ft, against 132 px in `photos/house-overview.png`, so about 0.18 ft/px. The figures below use 0.19 and are kept as a slightly conservative (long) estimate. The old figures' scale (about 0.213) is ruled out.
  - Upper, Kit 1, eaves only: about 165 ft. U-R1 ~34, U-E ~42, U-F ~40, U-W ~31, U-R2 ~18. The old estimate was 188 ft; U-W had been estimated at 46 ft.
  - Dormer U-A: about 18 ft (about 15 ft of curve plus the climb).
  - Lower, Kit 2: about 125 ft of strip (about 120 ft visible), leaving about 75 ft spare. L-R ~35, L-W ~30, L-F ~18, J ~13–14, L-P ~37 visible plus ~5 hidden. The porch can't be measured from the overhead images (tree cover), so L-P and J come from the front photo.
  - The garage canopy is unreachable within the 30 ft extension limit. See section 2.1 of the Option A PDF.
- **Keep in sync:** `lighting-estimate.md` was brought up to date on 2026-12-05 (footage, kit layout, shopping-list parts, labour and turnkey costs recomputed on the new footage). When footage or the plan changes in the PDFs, update it too. The PDFs are the source of truth. Its labour and turnkey $/hr and $/ft rates are from the 2026-12-04 research and were not re-checked.
