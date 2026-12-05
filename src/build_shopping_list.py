"""Build the owner's shopping list PDF for Option A (missing equipment, links and prices).

Usage: python3 src/build_shopping_list.py
Owner-only: this PDF contains pricing. Never merge it into the installer PDFs.
Prices are estimates: Amazon.ca blocks automated price checks, so each price
names where it came from. Re-check before buying.
"""
import pathlib, subprocess
from urllib.parse import quote_plus

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'install-pdf'
OUT.mkdir(exist_ok=True)
(ROOT / 'dist').mkdir(exist_ok=True)
CHECKED = '2026-12-05'


def amz(q):
    return 'https://www.amazon.ca/s?k=' + quote_plus(q)


# (item, why, qty to buy, unit low, unit high, price basis, link, link text, buy rule)
# buy rule: 'yes' = buy, 'check' = buy only if the check in "why" says so, 'opt' = optional
ITEMS = {
    'eufy S4 parts (buy before install day)': [
        ('eufy 12 ft extension cable for Permanent Outdoor Lights S4',
         'The plan uses 3 cables: 2 for the Kit 1 lead-in up the rear corner, 1 for the porch jumper J. '
         'Each 200 ft kit appears to include one 12 ft cable (check both boxes), so buy 1. '
         'Buy 2 if J measures over 11.5 ft.',
         '1 (2 if J &gt; 11.5 ft)', 20.99, 20.99, 'eufy Canada list price (sold out there on the check date)',
         amz('eufy 12ft extension cable permanent outdoor lights S4'), 'Amazon.ca search (eufy ASIN B0G2BCTNK2)', 'yes'),
        ('eufy splicer pair for Permanent Outdoor Lights S4',
         'Needed to put the J jumper cable in the middle of Kit 2. '
         'Kits reportedly include a splicing module: open the boxes first and buy only if no male + female splicer pair is included.',
         '1 pair', 25.00, 28.00, 'converted from US$18.99 on eufy US',
         amz('eufy S4 splicers pair'), 'Amazon.ca search (eufy ASIN B0GS2MX54P)', 'check'),
        ('eufy Driver Module for 200 ft S4 (T8C01121)',
         '<b>Optional.</b> Boosts the voltage so the far end of a long run is not dimmer (eufy quotes about 25% brighter). '
         'eufy recommends it for S4 runs over 150 ft: Kit 1 is about 183 ft; Kit 2 (about 125 ft) does not need one. '
         'The lights work without it. Buy it before install day, keep it <b>sealed</b>: the installers test Kit 1 without it (installer instructions, step 4.2) '
         'and fit it only if the far end looks dimmer. If not needed, return it unopened. Skip it if a Driver Module is already in the Kit 1 box. '
         'Needs eufy app 5.7.0+ and light firmware 3.0.7.5+.',
         '0&ndash;1', 40.00, 45.00, 'converted from US$29.99 on eufy US',
         amz('eufy driver module permanent outdoor lights S4 200ft'), 'Amazon.ca search (eufy ASIN B0G4VSDZ76)', 'opt'),
    ],
    'Electrical at the power point P': [
        ('Extra-duty "while-in-use" (bubble) outlet cover, deep',
         'Both power adapters plug into the outdoor outlet at P and stay plugged in, so the cover must close over two plugs. '
         'Buy only if the existing cover is a flat flip-lid or too shallow.',
         '1', 20.00, 35.00, 'typical Canadian retail (Canadian Tire, Rona)',
         amz('extra duty in use weatherproof outlet cover deep duplex'), 'Amazon.ca search', 'check'),
        ('Outdoor GFCI duplex outlet with in-use cover, installed',
         'Only if there is no outdoor GFCI outlet at P. This is wiring work: in Ontario it is done by a licensed electrical contractor (ESA). Not an Amazon item.',
         '1', 200.00, 400.00, 'rough installed range; get a quote',
         '', 'Licensed electrician', 'check'),
    ],
    'Mounting hardware (confirm with the installer first; many crews bring their own)': [
        ('Non-penetrating shingle-tab clips',
         'Hold the strip on the roof where it climbs to the half-round dormer (U-A). Screws through shingles are not allowed.',
         '1 pack', 12.00, 20.00, 'typical Amazon.ca pack of 50&ndash;100',
         amz('shingle tab light clips no nail'), 'Amazon.ca search', 'yes'),
        ('Vinyl siding clips (no-hole hook type)',
         'Hold the lead-in cables on the vinyl siding without drilling. About 20 needed.',
         '1 pack', 10.00, 20.00, 'typical Amazon.ca pack of 30&ndash;100',
         amz('vinyl siding clips no hole hook'), 'Amazon.ca search', 'yes'),
        ('Masonry screws (3/16 in) with cable clips',
         'Hold the J jumper cable along the front brick, fastened in the mortar joints only. About 10 needed.',
         '1 pack', 12.00, 20.00, 'typical Amazon.ca pack',
         amz('tapcon 3/16 masonry screws cable clips'), 'Amazon.ca search', 'yes'),
        ('Stainless #8 &times; 3/4 in pan-head screws',
         'Every pod is screwed into the fascia (about 260 pods across both kits). The kits include installation screws; buy only if they are not stainless or run short.',
         '1 box of 100&ndash;250', 12.00, 25.00, 'typical Amazon.ca box',
         amz('stainless steel 8 x 3/4 pan head screws'), 'Amazon.ca search', 'check'),
    ],
}


def money(x):
    return f'${x:,.2f}'


def qty_n(q):
    return 2 if q.startswith('1 (2') else 1


def build():
    rows, must_lo, must_hi, all_lo, all_hi = [], 0, 0, 0, 0
    for section, items in ITEMS.items():
        rows.append(f'<tr class="sec"><td colspan="5">{section}</td></tr>')
        for name, why, qty, lo, hi, basis, link, ltxt, rule in items:
            n_lo, n_hi = 1, qty_n(qty)
            all_lo += lo * n_lo; all_hi += hi * n_hi
            if rule == 'yes':
                must_lo += lo * n_lo; must_hi += hi * n_hi
            price = money(lo) if lo == hi else f'{money(lo)}&ndash;{money(hi)}'
            tag = {'yes': '<span class="tag buy">Buy</span>', 'check': '<span class="tag chk">Check first</span>',
                   'opt': '<span class="tag opt">Optional</span>'}[rule]
            href = f'<a href="{link}">{ltxt}</a>' if link else ltxt
            rows.append(f'<tr><td><b>{name}</b> {tag}<div class="why">{why}</div></td><td>{qty}</td>'
                        f'<td class="num">{price}<div class="basis">{basis}</div></td><td>{href}</td><td class="box"></td></tr>')

    html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><title>Shopping List: Option A, Eaves + Half-Round Dormer</title>
<style>
@page {{ size: Letter; margin: 0.55in 0.55in 0.6in;
  @bottom-left {{ content: "Shopping list, Option A (owner only: contains pricing)"; font: 8pt 'Noto Sans', sans-serif; color:#777; }}
  @bottom-right {{ content: "Page " counter(page) " of " counter(pages); font: 8pt 'Noto Sans', sans-serif; color:#777; }} }}
body {{ font-family: 'Noto Sans', 'DejaVu Sans', sans-serif; font-size: 9.3pt; line-height: 1.35; color: #1d1d1d; }}
h1 {{ font-size: 19pt; margin: 0 0 2pt; }} h2 {{ font-size: 12.5pt; margin: 12pt 0 5pt; border-bottom: 2px solid #333; padding-bottom: 2pt; }}
.sub {{ color: #555; font-size: 10.5pt; margin-bottom: 8pt; }}
table {{ border-collapse: collapse; width: 100%; margin: 4pt 0 8pt; }}
th, td {{ border: 1px solid #bbb; padding: 4pt 5pt; text-align: left; vertical-align: top; }}
th {{ background: #eee; }} tr {{ break-inside: avoid; }}
tr.sec td {{ background: #33475b; color: white; font-weight: 700; }}
td.num {{ text-align: right; white-space: nowrap; }} td.box {{ width: 22pt; }}
.why {{ font-size: 8.4pt; color: #333; margin-top: 2pt; }} .basis {{ font-size: 7.6pt; color: #777; white-space: normal; }}
.tag {{ font-size: 7.5pt; padding: 0 4pt; border-radius: 3pt; font-weight: 700; }}
.buy {{ background: #d9f0d9; color: #1d5e1d; }} .opt {{ background: #dbe8f7; color: #1f4f8a; }} .chk {{ background: #fff0c8; color: #7a5600; }}
.note {{ background: #fff6e0; border-left: 4px solid #e8890c; padding: 5pt 8pt; margin: 6pt 0; break-inside: avoid; }}
a {{ color: #1f5fa8; }}
ul {{ margin: 2pt 0 6pt; padding-left: 16pt; }}
</style></head><body>
<h1>Shopping List: Permanent Eave Lighting</h1>
<div class="sub">Option A: eaves + half-round dormer &nbsp;|&nbsp; Equipment not in the two eufy S4 200 ft kits &nbsp;|&nbsp; Prices checked {CHECKED}</div>

<div class="note"><b>Before ordering, open both S4 kit boxes</b> and count: 12 ft extension cables, splicers, any Driver Module, and the screws and clips. Items marked <i>Check first</i> may already be in the kits or on site. The <i>Optional</i> Driver Module is bought and returned unopened if the installers' test shows it is not needed.</div>

<table>
<colgroup><col style="width:47%"><col style="width:11%"><col style="width:17%"><col style="width:20%"><col></colgroup>
<tr><th>Item</th><th>Qty to buy</th><th>Est. unit price (CAD)</th><th>Where</th><th>&#10003;</th></tr>
{''.join(rows)}
</table>

<table style="width:60%">
<tr><th>Estimated spend (CAD, before tax and shipping)</th><th class="num">Range</th></tr>
<tr><td>Items marked <i>Buy</i> (without the optional Driver Module)</td><td class="num">${must_lo:,.0f}&ndash;${must_hi:,.0f}</td></tr>
<tr><td>Everything, if every <i>Check first</i> and <i>Optional</i> item is needed (includes the electrician)</td><td class="num">${all_lo:,.0f}&ndash;${all_hi:,.0f}</td></tr>
</table>

<h2>Electrical converters</h2>
<ul>
<li><b>No voltage converter or plug adapter is needed.</b> The S4 kits sold in Canada run on the standard 120 V household outlet and plug straight in.</li>
<li>The only "converter" in this plan is the <b>eufy Driver Module</b> above, a voltage transformer eufy recommends for runs over 150 ft. It applies to Kit 1 only and is optional: the lights work without it.</li>
<li>Do not use an indoor power bar or an indoor extension cord at P. Both adapters plug directly into the GFCI outlet under the in-use cover.</li>
</ul>

<h2>Notes on prices and links</h2>
<ul>
<li>Amazon.ca blocked automated price checks on {CHECKED}, so the links are Amazon.ca searches and the prices are estimates. Each price says where it came from. US prices are converted at about 1.40 CAD per USD.</li>
<li>For eufy parts, search Amazon.ca for the ASIN shown, or buy from eufy Canada (anker.com/ca) when back in stock. Third-party S4 cables, splicers and Driver Modules exist. Buy only ones that name the S4 (model T8L04) as compatible.</li>
<li><b>Returns:</b> Amazon generally takes unused items back within 30 days of delivery, and Amazon.com extends returns on items bought November 1 to December 31 until January 31 (not confirmed for Amazon.ca: check the return date on the product page). Buy from Amazon or eufy as the seller; third-party sellers set their own terms. eufy Canada (anker.com/ca) allows 30-day returns, with return shipping paid by the buyer. Make sure install day falls inside the return window.</li>
<li>Do not buy Y-splitters: the plan needs none, and each kit must stay one continuous run.</li>
</ul>
</body></html>'''
    html_path = OUT / 'shopping-list-A.html'
    html_path.write_text(html)
    pdf = ROOT / 'dist' / 'Shopping-List-A-with-half-round-dormer.pdf'
    subprocess.run(['google-chrome', '--headless', '--no-sandbox', '--disable-gpu', '--no-pdf-header-footer',
                    f'--print-to-pdf={pdf}', html_path.as_uri()], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(pdf, f'buy={must_lo:.2f}-{must_hi:.2f} all={all_lo:.2f}-{all_hi:.2f}')


if __name__ == '__main__':
    build()
