# home-lighting

![Front of the house at dusk with the planned eave lights in warm white (Option A, with the half-round dormer)](mockups/IMG_7958_warmwhite.jpg)

*Front of the house at dusk, Option A in warm white. This is a mockup, not a photo of the installed lights.*

Plan for permanent eave lighting on a two-storey house in Ottawa, ON, using two owner-supplied **eufy Permanent Outdoor Lights S4** kits (200 ft each). This is a planning project, not software: the scripts only produce documents and images.

## Outputs

| File | What it is | Audience |
|---|---|---|
| `dist/Installation-Instructions-A-with-half-round-dormer.pdf` | Option A: eaves plus the half-round dormer on the front roof | Installers |
| `dist/Installation-Instructions-B-eaves-only.pdf` | Option B: eaves only | Installers |
| `mockups/*.jpg` | Dusk renders of the lights on the house photos | Owner and installers |
| `lighting-estimate.md` | Owner estimate, including pricing | Owner only |
| `dist/Shopping-List-A-with-half-round-dormer.pdf` | Equipment to buy for Option A beyond the two kits, with Amazon.ca links and estimated prices | Owner only |

The installer PDFs never contain pricing; prices live only in the owner files. They are the source of truth for footage and run layout. `lighting-estimate.md` follows the same figures (updated 2026-12-05); if they ever disagree, the PDFs win.

## The plan in brief

- **Kit 1 (upper, orange):** the second-storey eaves, one continuous run from the power point P at the rear: `U-R1 → U-E → U-F (→ U-A) → U-W → U-R2`.
  - Option A adds the dormer (`U-A`). About 183 ft, about 17 ft spare.
  - Option B is eaves only. About 165 ft, about 35 ft spare.
- **Kit 2 (lower, blue):** the one-storey wing eaves, then a jumper cable (J) to the front porch, lit as a full gable triangle: `L-R → L-W → L-F → J → L-P`. About 125 ft of strip is used and about 75 ft is spare.
- **Not in scope:** the garage canopy (G). It is on the opposite side of the house from where Kit 2 runs, and reaching it would exceed the 30 ft extension-cable limit per kit. Option A's PDF (section 2.1) explains this in detail.

Footage is estimated from the photos and two overhead images (about ±10%). The scale is cross-checked against parked cars, the 6 ft patio door and the 16 ft garage door. Installers measure every section on site before mounting.

### eufy S4 limits the plan respects

- 200 ft of strip per controller, about 0.72 pods per ft (144 pods per kit).
- No Y-splits: each kit is one continuous run.
- Extension cable under 30 ft per kit; strip plus extension no more than 232 ft.
- The strip can be cut at marked points. A mid-run cable (J) needs an S4 splicer pair.

## Repository layout

```
dist/                    finished PDFs (installer instructions A and B, owner shopping list)
photos/                  house photos: IMG_*.HEIC originals and their 1600×1200 JPGs, plus overhead images
  IMG_7958.jpg           front (north)
  IMG_7959.jpg           garage side (east)
  IMG_7960.jpg           pool side (west)
  IMG_7961.jpg           rear (south), with power point P
  house-overview.png     overhead close-up of the house, north up
  GoogleMaps-overhead.png  wider overhead view with the street, for scale checks
mockups/                 rendered dusk mockups (JPG)
src/render.py            draws the light pods on the photos
src/build_instructions.py  builds both installer PDFs (HTML printed with headless Chrome)
src/build_shopping_list.py builds the Option A shopping list PDF (owner only, has prices)
install-pdf/             intermediate HTML for each option
```

## Rebuilding

Needs Python 3 with Pillow and numpy, ImageMagick, `google-chrome`, and poppler.

```bash
# 1. HEIC originals -> JPG (only if the photos change)
for f in photos/IMG_*.HEIC; do convert "$f" -auto-orient -resize 1600x1600 "${f%.HEIC}.jpg"; done

# 2. Render the mockups (Option B variants are *_noarch_*)
python3 src/render.py photos mockups

# 3. Build both installer PDFs
python3 src/build_instructions.py

# 4. Build the Option A shopping list (owner only)
python3 src/build_shopping_list.py
```

After any change, render the PDF pages to PNG (`pdftoppm -r 40 -png dist/<pdf> <prefix>`) and look at them: page overflow and overlapping labels only show up visually.

**Traced rooflines are duplicated.** The photo-coordinate polylines live in both `src/render.py` (`runs()`) and `src/build_instructions.py` (`markups()`), as does the `ARCH` dormer shape. Change one, change both.
