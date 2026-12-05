"""Render dusk mockups of the permanent eave lighting onto the house photos.

Usage: python3 render.py <photos_dir> <out_dir>
Option A = eaves + half-round dormer (Kit 1 ends at the pool-side rear corner; U-R2 unlit).
Option B = eaves only.
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# Half-round dormer trim on the front roof (outer edge), traced from IMG_7958.
ARCH = [(534 + 124 * math.cos(math.pi * (1 - i / 40)), 362 - 62 * math.sin(math.pi * (1 - i / 40))) for i in range(41)]

# Each run: (points in photo pixels, pod spacing at start, pod spacing at end).
def runs(option):
    front = [
        ([(100, 388), (965, 388)], 23, 23),                       # U-F upper front eave
        ([(687, 573), (653, 530), (243, 530)], 23, 23),           # L-P porch: west return + full fascia (incl. gable base)
        ([(340, 517), (453, 455), (560, 520)], 23, 23),           # L-P gable rakes (after hidden return under soffit)
        ([(947, 583), (1413, 593)], 24, 24),                      # L-F wing front eave
    ]
    if option == 'A':
        front.append((ARCH, 23, 23))                              # U-A half-round dormer
    rear = [
        ([(0, 72), (1092, 632)], 95, 36),                         # L-R rear one-storey eave
        ([(1015, 240), (1100, 207), (1265, 465)], 30, 30),        # U-R from C1 lead-in
        ([(1270, 465), (1475, 430), (1497, 600)], 24, 24),        # U-R / U-E corner
    ]
    if option == 'B':                                             # Option A: U-R2 intentionally unlit
        rear.append(([(670, 372), (1015, 240)], 30, 30))
    return {
        'IMG_7958': front,
        'IMG_7959': [([(220, 438), (785, 378)], 24, 24),          # U-E garage side, two planes
                     ([(795, 384), (1305, 302)], 24, 28)],
        'IMG_7960': [([(392, 590), (700, 593)], 40, 40),          # U-W visible parts
                     ([(900, 598), (1112, 601)], 40, 40),
                     ([(228, 697), (1362, 709)], 48, 48)],        # L-W wing pool-side eave
        'IMG_7961': rear,
    }

def pods(pts, s0, s1):
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    T = sum(L); out = []; t = s0 / 2
    while t < T:
        r = t; i = 0
        while r > L[i]:
            r -= L[i]; i += 1
        a, b = pts[i], pts[i + 1]; f = r / L[i]
        out.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, t / T))
        t += s0 + (s1 - s0) * (t / T)
    return out

def render(src, segs, palette, dst):
    im = Image.open(src).convert('RGB'); a = np.asarray(im).astype(float) / 255
    night = np.clip(a * 0.22 * np.array([0.85, 0.92, 1.25]), 0, 1)
    glow, core, wash = (Image.new('RGB', im.size) for _ in range(3))
    dg, dc, dw = ImageDraw.Draw(glow), ImageDraw.Draw(core), ImageDraw.Draw(wash)
    n = 0
    for pts, s0, s1 in segs:
        for x, y, f in pods(pts, s0, s1):
            sp = s0 + (s1 - s0) * f; r = max(2.5, sp * 0.11); c = palette(n); n += 1
            dg.ellipse([x - r * 3.2, y - r * 3.2, x + r * 3.2, y + r * 3.2], fill=c)
            dc.ellipse([x - r, y - r, x + r, y + r], fill=tuple(min(255, int(v * 0.4 + 170)) for v in c))
            dw.ellipse([x - sp * 1.2, y - sp * 0.3, x + sp * 1.2, y + sp * 3.5], fill=c)
    g = np.asarray(glow.filter(ImageFilter.GaussianBlur(7))).astype(float) / 255
    w = np.asarray(wash.filter(ImageFilter.GaussianBlur(40))).astype(float) / 255
    c = np.asarray(core.filter(ImageFilter.GaussianBlur(1.2))).astype(float) / 255
    out = night + a * w * 0.9 + w * 0.10 + g * 0.9 + c
    Image.fromarray((np.clip(out, 0, 1) * 255).astype('uint8')).save(dst, quality=88)

WARM = lambda n: (255, 176, 96)
HOLIDAY = lambda n: [(255, 40, 40), (40, 255, 80), (255, 200, 120)][n % 3]

if __name__ == '__main__':
    src_dir, out_dir = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    for opt, suffix in (('A', ''), ('B', '_noarch')):
        for name, segs in runs(opt).items():
            if opt == 'B' and name not in ('IMG_7958', 'IMG_7961'):
                continue  # identical in both options
            render(f'{src_dir}/{name}.jpg', segs, WARM, f'{out_dir}/{name}{suffix}_warmwhite.jpg')
        render(f'{src_dir}/IMG_7958.jpg', runs(opt)['IMG_7958'], HOLIDAY, f'{out_dir}/IMG_7958{suffix}_holiday.jpg')
