"""Build the installer instruction PDFs (Option A with the half-round dormer, Option B without).

Usage: python3 build_instructions.py
Needs: mockups rendered by mockups/render.py, photos/ JPGs, google-chrome.
"""
import math, pathlib, subprocess

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / 'install-pdf'
OUT.mkdir(exist_ok=True)

KIT1 = '#e8890c'   # upper
KIT2 = '#1f77b4'   # lower
GAP = '#d62728'
NOSCOPE = '#7f7f7f'

ARCH = [(534 + 124 * math.cos(math.pi * (1 - i / 40)), 362 - 62 * math.sin(math.pi * (1 - i / 40))) for i in range(41)]


def img(name):
    return (ROOT / name).as_uri()


def pl(pts, color, dash=False, width=7):
    p = ' '.join(f'{x:.0f},{y:.0f}' for x, y in pts)
    d = ' stroke-dasharray="22 14"' if dash else ''
    return f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"{d} opacity="0.92"/>'


def label(x, y, text, color, size=48):
    w = len(text) * size * 0.6 + 20
    return (f'<rect x="{x - w / 2:.0f}" y="{y - size * 0.85:.0f}" width="{w:.0f}" height="{size * 1.25:.0f}" rx="8" fill="white" stroke="{color}" stroke-width="4"/>'
            f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size}" font-weight="700" text-anchor="middle" fill="{color}">{text}</text>')


def marked_photo(name, shapes):
    return (f'<div class="ph"><img src="{img("photos/" + name + ".jpg")}">'
            f'<svg viewBox="0 0 1600 1200" preserveAspectRatio="none">{shapes}</svg></div>')


def markups(a):
    front = (pl([(100, 388), (965, 388)], KIT1) + label(300, 360, 'U-F', KIT1)
             + pl([(947, 583), (1413, 593)], KIT2) + label(1180, 560, 'L-F', KIT2)
             + pl([(947, 578), (687, 573)], KIT2, dash=True) + label(815, 625, 'J', KIT2)
             + pl([(687, 573), (653, 530), (243, 530)], KIT2) + pl([(340, 517), (453, 455), (560, 520)], KIT2)
             + pl([(243, 552), (340, 552)], KIT2, dash=True, width=4)
             + label(455, 600, 'L-P', KIT2))
    if a:
        front += pl(ARCH, KIT1) + label(534, 262, 'U-A', KIT1)
    garage = (pl([(220, 438), (785, 378)], KIT1) + pl([(795, 384), (1305, 302)], KIT1) + label(560, 360, 'U-E', KIT1)
              + pl([(135, 697), (605, 692), (648, 630)], NOSCOPE, dash=True) + label(380, 655, 'G (not in scope)', NOSCOPE, 40))
    pool = (pl([(392, 590), (700, 593)], KIT1) + pl([(900, 598), (1112, 601)], KIT1) + label(800, 560, 'U-W', KIT1)
            + pl([(228, 697), (1362, 709)], KIT2) + label(800, 760, 'L-W', KIT2))
    rear = (pl([(0, 72), (1092, 632)], KIT2) + label(470, 400, 'L-R', KIT2)
            + pl([(1015, 240), (1100, 207), (1265, 465), (1270, 465), (1475, 430), (1497, 600)], KIT1) + label(1250, 330, 'U-R1', KIT1)
            + pl([(1040, 255), (1040, 990)], KIT1, dash=True, width=6)
            + pl([(1080, 640), (1080, 990)], KIT2, dash=True, width=6)
            + label(1060, 1060, 'P: C1 + C2', '#222', 44))
    if a:
        rear += (pl([(670, 372), (1015, 240)], NOSCOPE, dash=True)
                 + label(850, 245, 'U-R2 not lit', NOSCOPE, 40) + label(640, 440, 'Kit 1 end', KIT1, 36))
    else:
        rear += pl([(670, 372), (1015, 240)], KIT1) + label(820, 255, 'U-R2', KIT1)
    return front, garage, pool, rear


def plan_svg(a):
    """Schematic roof plan, not to scale. Units: feet * 8, origin = NW corner of 2-storey block."""
    s = 8
    ox, oy = 33 * s, 14 * s
    P = lambda x, y: (ox + x * s, oy + y * s)
    def poly(pts, color, dash=False, w=5, arrow=False):
        p = ' '.join('%.0f,%.0f' % P(x, y) for x, y in pts)
        d = ' stroke-dasharray="10 7"' if dash else ''
        out = f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linejoin="round"{d}/>'
        if arrow:  # arrowhead at the middle of each long segment, pointing along the run
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                if math.dist((x0, y0), (x1, y1)) < 8:
                    continue
                (a0, b0), (a1, b1) = P(x0, y0), P(x1, y1)
                mx, my, ang = (a0 + a1) / 2, (b0 + b1) / 2, math.degrees(math.atan2(b1 - b0, a1 - a0))
                out += f'<path d="M-9,-8 L9,0 L-9,8 z" fill="{color}" transform="translate({mx:.0f},{my:.0f}) rotate({ang:.0f})"/>'
        return out
    def rect(x0, y0, x1, y1, fill, stroke='#555'):
        (a0, b0), (a1, b1) = P(x0, y0), P(x1, y1)
        return f'<rect x="{a0}" y="{b0}" width="{a1 - a0}" height="{b1 - b0}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
    def txt(x, y, t, color='#222', size=13, weight=700, anchor='middle'):
        a0, b0 = P(x, y)
        return f'<text x="{a0}" y="{b0}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{t}</text>'
    out = []
    # buildings
    out.append(rect(-20, 0, 0, 47, '#eef3f8'))          # one-storey wing + rear section (west)
    out.append(rect(0, 40, 20, 47, '#eef3f8'))          # rear one-storey section
    out.append(rect(0, 0, 45, 40, '#fbeee0'))           # 2-storey
    out.append(rect(20, 40, 45, 47, '#fbeee0'))         # 2-storey rear bump-out
    out.append(rect(15, -6, 37, 0, '#eef3f8'))          # porch
    out.append(rect(45, 26, 48, 40, '#f2f2f2', NOSCOPE))  # garage canopy
    out.append(txt(22, 22, '2-STOREY', '#a0601a', 14) + txt(22, 25, '(upper eave = Kit 1)', '#a0601a', 11, 400))
    out.append(txt(-10, 22, '1-STOREY', '#1f5f8b', 13) + txt(-10, 25, 'wing', '#1f5f8b', 11, 400))
    out.append(txt(26, -2, 'PORCH', '#1f5f8b', 11))
    out.append(txt(55, 34, 'Garage canopy G', NOSCOPE, 11, 400) + txt(55, 36.2, 'not in scope', NOSCOPE, 11, 400))
    out.append(txt(55, 30, 'Garage door', '#555', 11, 400))
    # elevations
    out.append(txt(-9, -11.5, 'FRONT (north, street)', '#222', 14))
    out.append(txt(0, 56, 'REAR (south, patio)', '#222', 14))
    a0, b0 = P(-26, 24); out.append(f'<text x="{a0}" y="{b0}" font-size="14" font-weight="700" transform="rotate(-90 {a0} {b0})" text-anchor="middle">POOL SIDE (west)</text>')
    a0, b0 = P(62, 14); out.append(f'<text x="{a0}" y="{b0}" font-size="14" font-weight="700" transform="rotate(90 {a0} {b0})" text-anchor="middle">GARAGE SIDE (east)</text>')
    # Kit 1 upper loop (drawn 1 ft inside the outline), counter-clockwise seen from above
    k1 = [(20, 41.5), (20, 46), (44, 46), (44, 1), (1, 1), (1, 39)] + ([] if a else [(19, 39)])
    out.append(poly(k1, KIT1, w=5, arrow=True))
    if a:
        out.append(poly([(1, 39), (19, 39)], NOSCOPE, dash=True, w=4))
        out.append(txt(10, 37.6, 'U-R2 not lit (planned)', NOSCOPE, 11))
        cx, cy = P(23, 1); r = 4 * s
        out.append(f'<path d="M{cx - r},{cy} A{r},{r * 0.7} 0 0 1 {cx + r},{cy}" fill="none" stroke="{KIT1}" stroke-width="5"/>')
        out.append(txt(23, 6.5, 'U-A half-round dormer', KIT1, 11))
    # Kit 2 lower
    k2 = [(19, 47.8), (-20.8, 47.8), (-20.8, -0.8), (-0.5, -0.8)]
    out.append(poly(k2, KIT2, w=5, arrow=True))
    out.append(poly([(-0.5, -0.8), (14.2, -0.8)], KIT2, dash=True, w=4))
    out.append(poly([(14.2, -0.8), (14.2, -6.8), (37.8, -6.8)], KIT2, w=5))
    out.append(poly([(37.8, -5.4), (30, -5.4)], KIT2, dash=True, w=2.5))
    gx0, gy0 = P(22, -6.8); gx1, gy1 = P(30, -6.8); gpx, gpy = P(26, -9.5)
    out.append(f'<polyline points="{gx0},{gy0} {gpx},{gpy} {gx1},{gy1}" fill="none" stroke="{KIT2}" stroke-width="5"/>')
    out.append(txt(7, -1.8, 'J (extension cable)', KIT2, 10, 400))
    # section labels
    for x, y, t, c in [(32, 44.8, 'U-R1', KIT1), (41.5, 17, 'U-E', KIT1), (35, 2.8, 'U-F', KIT1), (5, 17, 'U-W', KIT1),
                       *([] if a else [(5, 41.6, 'U-R2', KIT1)]), (-1, 50, 'L-R', KIT2), (-23, 30, 'L-W', KIT2), (-10, -2, 'L-F', KIT2),
                       (34, -8, 'L-P', KIT2)]:
        out.append(txt(x, y, t, c, 12))
    # power point
    px, py = P(20, 47)
    out.append(f'<circle cx="{px}" cy="{py}" r="11" fill="#222"/><text x="{px}" y="{py + 4}" font-size="11" fill="white" font-weight="700" text-anchor="middle">P</text>')
    out.append(txt(23, 50.5, 'P = power point: C1 + C2 controllers', '#222', 11, 400, 'start'))
    out.append(txt(23, 52.3, 'shared outdoor GFCI, rear inside corner', '#222', 11, 400, 'start'))
    # end markers
    for (x, y, t, c) in ([(5 if a else 17, 42.3, 'Kit 1 end', KIT1)] + [(18.5, -8.2, 'Kit 2 end', KIT2)]):
        out.append(txt(x, y, t, c, 10, 400))
    return f'<svg viewBox="0 0 {98 * s} {72 * s}" class="plan">{"".join(out)}</svg>'


def build(a):
    opt = 'A' if a else 'B'
    title = ('Option A: Eaves + Half-Round Dormer' if a else 'Option B: Eaves Only (no dormer)')
    sfx = '' if a else '_noarch'
    front, garage, pool, rear = markups(a)
    k1_planned = '~190' if a else '~188'
    k1_spare = '~10 (cut off at the pool-side rear corner)' if a else '~12 (cut off at the end)'
    upper_total = '~190 (178&ndash;200)' if a else '~188 (175&ndash;195)'
    lit_total = '~307' if a else '~305'
    hours = '15&ndash;21' if a else '14&ndash;20'

    arch_row = ('<tr><td>U-A</td><td>Half-round dormer: climb ~1.5 ft up the roof each side + curved trim (~17 ft)</td><td>Front</td><td>~20</td><td>~14</td><td></td></tr>'
                if a else '')
    arch_step = '''
<h3>4.4 U-A: half-round dormer (Option A only)</h3>
<ol>
<li>Roof access from the front at the dormer. Use roof anchors and fall arrest. The front roof is a moderate-pitch hip; work only on a dry, snow-free and frost-free roof.</li>
<li>Run U-F from the garage-side corner until the strip reaches the eave directly below the dormer's <b>left base (as seen from the street)</b>.</li>
<li>Turn the strip up the roof to the dormer base, about 1.5 ft. Hold it down with <b>non-penetrating shingle-tab clips</b>. <b>Never screw through shingles.</b></li>
<li>Follow the <b>outer face of the curved white trim</b> around the arch. Keep the same offset from the trim edge all the way round so the curve reads cleanly from the street. Pre-drill and screw <b>every pod</b>. Add a cable clip mid-span wherever the cable lifts off the curve.</li>
<li>At the right base, come back down the roof (shingle-tab clips) to the eave and carry on with U-F toward the pool side.</li>
<li>Expect about 12&ndash;14 pods on the arch. Check from the street that the arch is centred and even before moving on.</li>
</ol>''' if a else ''
    r2_step = ('<li><b>Planned end:</b> Kit 1 <b>ends at the pool-side rear corner</b>, where U-W meets the rear wall. Place the last pod within about 3 in of the corner. <b>Do not continue onto U-R2</b>, even if strip is left over: a partly lit U-R2 looks unfinished. U-R2 stays unlit by design. Cut the excess (about 10 ft) at the nearest cut mark (step 4.6).</li>'
               if a else
               '<li><b>U-R2</b> (rear, pool-side part): continue toward P and stop about 6 in before the lead-in point. Cut the excess (~12 ft) at the nearest cut mark (step 4.6).</li>')
    decision = ('''<p class="note"><b>Option A footage check:</b> Kit 1 has a <b>planned end at the pool-side rear corner</b>, so U-R2 (~18 ft) is not lit. Measured U-R1 + U-E + U-F + U-A + U-W must be <b>200 ft or less</b>; about 10 ft of slack is expected. If it is over 200 ft, <b>stop and call the owner before mounting</b>: the run would end on U-W, which is visible from the patio.</p>'''
                if a else
                '''<p class="note"><b>Option B footage check:</b> measured U-R1 + U-E + U-F + U-W + U-R2 must be 200 ft or less. If it is more, the run ends short on U-R2 by the difference; call the owner if that is over 10 ft.</p>''')

    html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>Installation Instructions: Permanent Eave Lights, {title}</title>
<style>
@page {{ size: Letter; margin: 0.55in 0.6in 0.65in 0.6in;
  @bottom-left {{ content: "Permanent eave lighting: installation instructions, {title}"; font: 8pt 'Noto Sans', sans-serif; color:#777; }}
  @bottom-right {{ content: "Page " counter(page) " of " counter(pages); font: 8pt 'Noto Sans', sans-serif; color:#777; }} }}
body {{ font-family: 'Noto Sans', 'DejaVu Sans', sans-serif; font-size: 9.6pt; line-height: 1.38; color: #1d1d1d; }}
h1 {{ font-size: 21pt; margin: 0 0 4pt; }} h2 {{ font-size: 14pt; margin: 14pt 0 6pt; border-bottom: 2px solid #333; padding-bottom: 2pt; break-after: avoid; }}
h3 {{ font-size: 11pt; margin: 10pt 0 4pt; break-after: avoid; }}
.sub {{ font-size: 12pt; color: #555; margin-bottom: 10pt; }}
table {{ border-collapse: collapse; width: 100%; margin: 4pt 0 8pt; break-inside: avoid; }}
th, td {{ border: 1px solid #bbb; padding: 3pt 5pt; text-align: left; vertical-align: top; }}
th {{ background: #eee; }} td.num {{ text-align: right; }}
.k1 {{ color: {KIT1}; font-weight: 700; }} .k2 {{ color: {KIT2}; font-weight: 700; }}
.ph {{ position: relative; width: 100%; }} .ph img {{ width: 100%; display: block; }}
.ph svg {{ position: absolute; inset: 0; width: 100%; height: 100%; font-family: 'Noto Sans', sans-serif; }}
figure {{ margin: 4pt 0 10pt; break-inside: avoid; }} figcaption {{ font-size: 8.5pt; color: #444; margin-top: 3pt; }}
.grid2 figure img {{ width: 92% !important; }} .grid2 .ph {{ width: 92%; }} .grid2 .ph img {{ width: 100% !important; }}
.one figure {{ width: 71%; margin: 0 auto 8pt; }}
.grid2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10pt; }}
.note {{ background: #fff6e0; border-left: 4px solid {KIT1}; padding: 5pt 8pt; break-inside: avoid; }}
.warn {{ background: #fdecec; border-left: 4px solid {GAP}; padding: 5pt 8pt; break-inside: avoid; }}
.box {{ border: 1.5px solid #333; padding: 6pt 10pt; break-inside: avoid; }}
.plan {{ width: 100%; font-family: 'Noto Sans', sans-serif; }}
.pb {{ break-before: page; }} ol, ul {{ margin: 2pt 0 6pt; padding-left: 18pt; }} li {{ margin: 1.5pt 0; }}
.check li {{ list-style: none; }} .check li::before {{ content: "\\2610  "; }}
</style></head><body>

<h1>Permanent Eave Lighting: Installation Instructions</h1>
<div class="sub">{title} &nbsp;|&nbsp; Two-storey detached house, Ottawa, ON &nbsp;|&nbsp; Owner-supplied eufy kits</div>

<figure><img src="{img('mockups/IMG_7958' + sfx + '_warmwhite.jpg')}" style="width:82%"><figcaption>Front, expected result in warm white ({'with' if a else 'without'} the half-round dormer).</figcaption></figure>

<div class="box"><b>Job summary</b>
<table>
<tr><th>Lights (owner supplied)</th><td>2 &times; eufy Permanent Outdoor Lights S4, 200 ft, 144 RGBWW pods per kit (400 ft total)</td></tr>
<tr><th>Kit 1 (Upper)</th><td>{'2nd-storey eaves plus the half-round dormer on the front roof, ending at the pool-side rear corner (U-R2 unlit by design, about 10 ft of slack)' if a else 'All 2nd-storey eaves'}. One continuous run from power point P.</td></tr>
<tr><th>Kit 2 (Lower)</th><td>One-storey wing eaves (rear, pool side, front), then a jumper cable to the front porch, lit as a full gable triangle.</td></tr>
<tr><th>Not in scope</th><td>{'Garage canopy (G); rear upper eave U-R2 (planned end).' if a else 'Garage canopy (G) and the half-round dormer on the front roof.'}</td></tr>
<tr><th>Lit footage</th><td>{lit_total} linear ft of 400 ft available</td></tr>
<tr><th>Crew &amp; time</th><td>2 installers, one full day on site ({hours} person-hours)</td></tr>
<tr><th>Power</th><td>One outdoor GFCI duplex with in-use cover at P (rear inside corner, by the AC unit). Both controllers plug in here.</td></tr>
</table></div>

<h2 class="pb">1. Footage plan (linear feet)</h2>
<p>The lights follow the roofline, so all quantities are <b>linear feet</b>. The estimates are scaled from photos and an aerial image and are accurate to about &plusmn;10%. <b>Measure every section on site and fill in the "Measured" column before mounting anything.</b> Pods average 0.72 per foot (144 per 200 ft).</p>
<h3><span class="k1">Kit 1: Upper</span> (counter-clockwise seen from above, starting and ending at P)</h3>
<table>
<tr><th>ID</th><th>Section</th><th>Elevation</th><th>Est. ft</th><th>Est. pods</th><th>Measured ft</th></tr>
<tr><td>lead-in</td><td>Extension cable from controller C1 up the rear inside corner beside the downspout to the upper eave (unlit)</td><td>Rear</td><td>~22 (2 &times; 12 ft cables)</td><td>0</td><td></td></tr>
<tr><td>U-R1</td><td>Rear upper eave: bump-out side face and rear face to the garage-side corner</td><td>Rear</td><td>~32</td><td>~23</td><td></td></tr>
<tr><td>U-E</td><td>Garage-side upper eave, two wall planes with a step</td><td>Garage side</td><td>~47</td><td>~34</td><td></td></tr>
<tr><td>U-F</td><td>Front upper eave</td><td>Front</td><td>~45</td><td>~32</td><td></td></tr>
{arch_row}
<tr><td>U-W</td><td>Pool-side upper eave, above the one-storey wing roof (work from that roof)</td><td>Pool side</td><td>~46</td><td>~33</td><td></td></tr>
{'<tr><td>U-R2</td><td><b>Not lit in Option A</b> (planned end): rear upper eave, pool-side part</td><td>Rear</td><td>0 (~18 unlit)</td><td>0</td><td></td></tr>' if a else '<tr><td>U-R2</td><td>Rear upper eave, pool-side part, back toward P</td><td>Rear</td><td>~18</td><td>~13</td><td></td></tr>'}
<tr><th></th><th>Kit 1 lit total</th><th></th><th>{upper_total}</th><th></th><th></th></tr>
</table>
{decision}
<h3><span class="k2">Kit 2: Lower</span> (starting at P)</h3>
<table>
<tr><th>ID</th><th>Section</th><th>Elevation</th><th>Est. ft</th><th>Est. pods</th><th>Measured ft</th></tr>
<tr><td>lead-in</td><td>Controller C2 to the one-storey rear eave (adapter cord if it reaches; otherwise extension cable)</td><td>Rear</td><td>~6&ndash;8</td><td>0</td><td></td></tr>
<tr><td>L-R</td><td>Rear one-storey eave, heading toward the pool side</td><td>Rear</td><td>~28</td><td>~20</td><td></td></tr>
<tr><td>L-W</td><td>One-storey wing eave along the pool side</td><td>Pool side</td><td>~30</td><td>~22</td><td></td></tr>
<tr><td>L-F</td><td>One-storey wing front eave, to the brick corner</td><td>Front</td><td>~22</td><td>~16</td><td></td></tr>
<tr><td>J</td><td>Jumper: extension cable along the front brick wall from the wing to the porch (unlit)</td><td>Front</td><td>~13&ndash;14</td><td>0</td><td></td></tr>
<tr><td>L-P</td><td>Porch, full gable triangle: side return, full front fascia (including the gable base) to the far end, ~5 ft hidden return under the porch soffit, then up the left rake and down the right rake</td><td>Front</td><td>~37 visible + ~5 hidden</td><td>~27 + ~4</td><td></td></tr>
<tr><th></th><th>Kit 2 strip used</th><th></th><th>~122 (~117 visible)</th><th>~88</th><th></th></tr>
</table>

<h3>Strip usage per kit</h3>
<table>
<tr><th>Kit</th><th>Strip available</th><th>Planned lit</th><th>Extension cable (max 30 ft per kit)</th><th>Spare strip cut off (return to owner)</th></tr>
<tr><td class="k1">Kit 1 Upper</td><td class="num">200 ft</td><td class="num">{k1_planned} ft</td><td>Lead-in only: 2 &times; 12 ft = 24 ft</td><td>{k1_spare}</td></tr>
<tr><td class="k2">Kit 2 Lower</td><td class="num">200 ft</td><td class="num">~122 ft</td><td>J: 1 &times; 12 ft (or 2 &times; 12 ft if J is over 11.5 ft; then C2 must need no lead-in cable), plus 1 pair of S4 splicers</td><td>~78 ft</td></tr>
</table>

<div class="warn"><b>Product limits (eufy S4), do not exceed:</b>
<ul>
<li>200 ft of strip per controller.</li>
<li>No Y-splits or branches: each kit is one continuous run.</li>
<li>Extension cable total under 30 ft per kit, or the lights may flicker.</li>
<li>Strip plus extension cable no more than 232 ft.</li>
<li>Cut the strip only at the marked cut points and seal the end as the eufy manual instructs.</li>
<li>Leftover strip from one kit cannot be added to the other kit.</li>
<li>Putting an extension cable in the middle of a run (J) means cutting the strip and reconnecting both sides with an <b>eufy S4 splicer pair</b>. Confirm the method in the eufy manual.</li>
</ul></div>

<h2 class="pb">2. Run plan</h2>
{plan_svg(a)}
<p style="font-size:8.5pt">Schematic, not to scale. <span class="k1">Orange = Kit 1 (upper eaves)</span>, <span class="k2">blue = Kit 2 (lower eaves and porch)</span>, dashed = unlit extension cable (thin blue dashed at the porch = hidden return under the porch soffit), grey = not in scope{' or planned unlit (U-R2)' if a else ''}. Arrows show the run direction from the controller.</p>
<figure><img src="{img('House overview.png')}" style="width:55%"><figcaption>Aerial reference (north up). The street is at the top right, the driveway and garage at the bottom right, the pool on the left.</figcaption></figure>

<h2 class="pb">3. Sections marked on site photos</h2>
<div class="one">
<figure>{marked_photo('IMG_7958', front)}<figcaption>Front (north). U-F{' and U-A' if a else ''} = Kit 1. L-F, J and L-P = Kit 2. The porch is lit as a full triangle: the whole fascia including the gable base, then a hidden return under the porch soffit (thin dashed) to the left rake, up to the peak and down the right rake.</figcaption></figure>
<figure>{marked_photo('IMG_7959', garage)}<figcaption>Garage side (east). U-E follows both wall planes and the step between them. The garage canopy G is not in scope.</figcaption></figure>
<figure>{marked_photo('IMG_7960', pool)}<figcaption>Pool side (west). L-W is worked from the patio. U-W is worked from the one-storey roof.</figcaption></figure>
<figure>{marked_photo('IMG_7961', rear)}<figcaption>Rear (south). Power point P with both controllers. The Kit 1 lead-in runs up beside the downspout{'. Kit 1 ends at the pool-side corner; U-R2 (grey dashed) is unlit by design' if a else ''}.</figcaption></figure>
</div>

<h2 class="pb">4. Installation procedure</h2>
<h3>4.1 Before install day</h3>
<ul>
<li><b>Power:</b> confirm there is an outdoor GFCI duplex with an in-use (bubble) cover at P. If there isn't, the owner arranges a licensed electrical contractor (ESA) to install it first. Installers do not modify house wiring.</li>
<li><b>Materials from the owner:</b> both S4 kits, <b>3 &times; 12 ft S4 extension cables</b> (4 if J is over 11.5 ft), and <b>1 pair of S4 splicers</b> for J. The splicers were listed as sold out on eufy Canada, so confirm they are on hand before install day.</li>
<li><b>Weather:</b> no roof work on snow, ice or frost. Store the strips in a heated vehicle until use, because cold cable is stiff and kinks easily. The adhesive pads do not bond reliably in winter, so <b>every pod is screwed</b>.</li>
<li><b>Daylight:</b> about 8.5 h in December. Start the upper level (Kit 1) first thing.</li>
</ul>

<h3>4.2 Site walk, measurement and bench test (about 1 h)</h3>
<ol>
<li>Walk all four elevations with these pages. Confirm the section IDs, P and the jumper route J.</li>
<li>Measure every section with a laser or measuring wheel and fill in the "Measured" column. Apply the footage check in section 1.</li>
<li><b>Bench test before mounting:</b> on the ground, connect each strip to its controller and power adapter. Pair both in the eufy app according to the kit manual. Confirm every pod lights in white and in colour. Label the reels "Kit 1: Upper" and "Kit 2: Lower". <b>Do not cut anything yet.</b></li>
</ol>

<h3>4.3 Mounting standard (applies to every section)</h3>
<ul>
<li><b>Position:</b> mount on the lower part of the aluminum fascia, pods facing down and out. Keep the same offset from the fascia's bottom edge everywhere (about &frac12; in), so the line reads straight from the street.</li>
<li><b>Fastening:</b> use one stainless screw through every pod's screw hole into the wood sub-fascia. Pre-drill the aluminum with a 1/8 in bit. Do not rely on the adhesive alone.</li>
<li><b>Never fasten</b> into or through gutters, gutter hangers, shingles, downspouts, or vinyl soffit panels on their own.</li>
<li><b>Cable:</b> keep the cable taut between pods with no sag. At outside corners, bend gradually with no kinks, and place a pod within about 3 in of each side of the corner. Follow every wall step and inside corner along the fascia; never span through the air.</li>
<li><b>Connectors:</b> point connectors down with a drip loop. Never leave a connector where water collects, such as inside a gutter or on a roof valley.</li>
<li><b>Lead-ins and jumpers:</b> on vinyl siding, use non-penetrating siding clips every 16&ndash;18 in. On brick, use masonry screws or plugs <b>in the mortar joints only</b>, not in the brick face.</li>
</ul>

<h3>4.4 <span class="k1">Kit 1: Upper</span></h3>
<ol>
<li>Mount controller <b>C1</b> at P, at least 18 in above grade, clear of the AC unit and gas meter. Plug it into the GFCI under the in-use cover.</li>
<li><b>Lead-in:</b> 2 &times; 12 ft extension cables up the rear inside corner, beside the downspout (not fastened to it), to the upper eave. Clip every 16&ndash;18 in.</li>
<li><b>U-R1:</b> start the strip at the top of the lead-in. Run along the bump-out's side face, around the corner, along the rear face to the garage-side corner.</li>
<li><b>U-E:</b> follow both wall planes and the step on the garage side. Keep ladders clear of the electrical meter and the garage canopy.</li>
<li><b>U-F:</b> run the full front eave{'. At the dormer, follow step 4.4a' if a else ''}. Watch for the front maple's branches near the eave; do not let them rest on the cable.</li>
<li><b>U-W:</b> run the pool-side upper eave, working from the one-storey wing roof with fall protection.</li>
{r2_step}
<li>Power on and check all of Kit 1 before cutting, then cut and seal according to the eufy manual.</li>
</ol>
{arch_step.replace('<h3>4.4 U-A', '<h3>4.4a U-A') if a else ''}

<h3>4.5 <span class="k2">Kit 2: Lower</span></h3>
<ol>
<li>Mount controller <b>C2</b> at P beside C1 and plug it into the second GFCI receptacle. Take the lead-in to the one-storey rear eave, by the adapter cord if it reaches.</li>
<li><b>L-R:</b> run along the rear one-storey eave toward the pool side.</li>
<li><b>L-W:</b> around the corner and along the pool-side wing eave. Set ladders on the patio stone, <b>never on the pool cover or coping</b>.</li>
<li><b>L-F:</b> around the front corner and along the wing's front eave to the brick corner of the two-storey wall.</li>
<li><b>J (jumper):</b> measure from the end of L-F to the porch's side return. If it is 11.5 ft or less, use 1 &times; 12 ft cable. If it is more, use 2 &times; 12 ft and make sure C2 uses no lead-in extension, because the total must stay under 30 ft. Run it level along the front brick at fascia height, fastened in mortar joints.</li>
<li><b>L-P (porch, full gable triangle):</b> this is one continuous run.
<ol type="a">
<li>Start at the side return closest to the wing.</li>
<li>Run along the <b>full</b> front fascia, including the base of the gable, to the far end (left, as seen from the street).</li>
<li>Turn under the porch and run the strip back about 5 ft along the <b>underside of the porch soffit or beam</b>, out of sight from the street, to directly below the left base of the gable. The 3&ndash;4 pods here face down and light the porch steps. If the app allows individual pods to be switched off, the owner may switch these off.</li>
<li>Come out to the front at the left base, go up the left rake to the peak, then down the right rake. <b>Kit 2 ends at the right base of the gable.</b></li>
<li>Keep the rake pods at the same offset as on the fascia so the triangle reads as one clean shape.</li>
</ol>
A closed triangle plus the fascia either side cannot be traced in one pass without doubling back. The hidden return under the soffit replaces an extra extension cable, which would exceed the 30 ft limit.</li>
<li>Power on and check, then cut the excess (about 78 ft) at the nearest cut mark after the right base of the gable. Seal the end and give the leftover strip to the owner.</li>
</ol>

<h3>4.6 Cutting, final test and app setup</h3>
<ol>
<li>Cut only after the whole kit has been mounted and tested, at the cut point nearest the planned end. Seal the cut end with the supplied end cap or sealing method in the eufy manual.</li>
<li>If the app asks for strip length or pod count after cutting, enter the actual number of pods for each kit.</li>
<li>Name the devices <b>"Upper eaves"</b> and <b>"Lower eaves"</b>, group them so scenes stay in sync, and set warm white as the default. Confirm the on/off schedule with the owner.</li>
<li>If possible, walk all four sides at dusk and fix any pod that is crooked, dim or out of line.</li>
</ol>

<h2>5. Safety and site notes</h2>
<ul>
<li><b>Heights:</b> the upper eave is about 20&ndash;22 ft, so use a 28&ndash;32 ft extension ladder with a standoff. The lower eaves are about 9&ndash;10 ft, so a 10 ft step ladder or 16 ft extension ladder will do. Follow Ontario fall-protection requirements (O. Reg. 213/91). Workers using fall protection need valid Working at Heights training.</li>
<li><b>Roof work</b> (U-W{', U-A' if a else ''}): anchors and harness required. No roof work with snow, ice or frost.</li>
<li><b>Do not lean ladders on</b> the gas meter, AC unit, electrical meter, downspouts, gutters or the garage canopy.</li>
<li><b>Pool side:</b> the pool is closed for the winter. Keep ladder feet on solid patio stone.</li>
<li><b>Driveway:</b> coordinate vehicle moves with the owner before working on the garage side.</li>
</ul>

<h2>6. Time plan (2-person crew)</h2>
<table>
<tr><th>Task</th><th>Person-hours</th></tr>
<tr><td>Site walk, measuring, bench test</td><td>2&ndash;3</td></tr>
<tr><td>Kit 1: lead-in and upper eaves (~188 ft)</td><td>8&ndash;11</td></tr>
{'<tr><td>Kit 1: half-round dormer (roof access, curved run)</td><td>1&ndash;1.5</td></tr>' if a else ''}
<tr><td>Kit 2: lower eaves, jumper, porch triangle (~122 ft)</td><td>3.5&ndash;4.5</td></tr>
<tr><td>Cutting, final test, app setup, clean-up</td><td>1&ndash;2</td></tr>
<tr><th>Total</th><th>{hours}</th></tr>
</table>

<h2>7. Handover checklist</h2>
<ul class="check">
<li>Every pod screwed into the fascia; no fasteners in gutters, shingles or soffit vents.</li>
<li>Both kits light fully in white and in colour; no flicker.</li>
<li>Cut ends sealed; connectors pointing down with drip loops.</li>
<li>Lead-ins and the jumper clipped neatly; in-use cover closes over both plugs.</li>
<li>App devices named, grouped and scheduled; owner shown how to use them.</li>
<li>Leftover strip (about 78 ft from Kit 2 and {'10' if a else '12'} ft from Kit 1) and unused cables given to the owner.</li>
<li>Gutters and ground cleared of debris; photos taken of all four elevations at dusk.</li>
</ul>

<h2 class="pb">8. Expected result (mockups)</h2>
<p style="font-size:8.5pt;color:#555">The mockups show where the lights go and roughly how they will look, not exact brightness or pod spacing.</p>
<div class="grid2">
<figure><img src="{img('mockups/IMG_7958' + sfx + '_warmwhite.jpg')}" style="width:100%"><figcaption>Front, warm white.</figcaption></figure>
<figure><img src="{img('mockups/IMG_7958' + sfx + '_holiday.jpg')}" style="width:100%"><figcaption>Front, holiday colours (an app scene; no change to the install).</figcaption></figure>
<figure><img src="{img('mockups/IMG_7959_warmwhite.jpg')}" style="width:100%"><figcaption>Garage side: upper eave only.</figcaption></figure>
<figure><img src="{img('mockups/IMG_7960_warmwhite.jpg')}" style="width:100%"><figcaption>Pool side: upper and lower eaves.</figcaption></figure>
<figure><img src="{img('mockups/IMG_7961' + sfx + '_warmwhite.jpg')}" style="width:100%"><figcaption>Rear{': U-R2, the upper eave above the one-storey roof, is unlit by design; Kit 1 ends at the pool-side corner' if a else ''}.</figcaption></figure>
</div>
</body></html>'''
    html_path = OUT / f'option-{opt}.html'
    html_path.write_text(html)
    pdf = ROOT / ('Installation-Instructions-A-with-half-round-dormer.pdf' if a else 'Installation-Instructions-B-eaves-only.pdf')
    subprocess.run(['google-chrome', '--headless', '--no-sandbox', '--disable-gpu', '--allow-file-access-from-files',
                    '--no-pdf-header-footer', f'--print-to-pdf={pdf}', html_path.as_uri()], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(pdf)


if __name__ == '__main__':
    build(True)
    build(False)
