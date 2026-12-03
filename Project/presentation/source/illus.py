"""Formal title illustration: stacked manuscript pages with a research -> review -> writing pipeline."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, SS = 2667, 1500, 2          # 200 px per inch at 13.333 x 7.5 in; supersampled x2
rng = np.random.default_rng(11)

NAVY = (31, 43, 58); NAVY2 = (23, 33, 46)
TEAL = (31, 95, 107); TEAL_D = (20, 66, 76); TEAL_L = (120, 170, 165); MINT = (207, 224, 220)
OCHRE = (214, 152, 52); OCHRE_L = (240, 196, 110); OCHRE_D = (184, 128, 31)
CORAL = (208, 90, 60); CORAL_L = (232, 132, 100)
CREAM = (251, 246, 236); CREAM_D = (226, 214, 192)
SKIN = (232, 176, 136); SKIN_D = (205, 142, 104)
PLUM = (140, 74, 107)

def S(v):  # scale to supersampled pixels
    return v * SS

canvas = Image.new("RGBA", (S(W), S(H)), NAVY + (255,))

def gradient(size, c1, c2, angle=90):
    w, h = size
    a = math.radians(angle)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = (xx * math.cos(a) + yy * math.sin(a))
    t = (t - t.min()) / max(t.max() - t.min(), 1)
    c1 = np.array(c1, np.float32); c2 = np.array(c2, np.float32)
    img = c1 * (1 - t[..., None]) + c2 * t[..., None]
    return Image.fromarray(img.clip(0, 255).astype(np.uint8), "RGB")

def paint(target, draw_fn, c1, c2=None, angle=90, alpha=255, blur=0):
    mask = Image.new("L", target.size, 0)
    draw_fn(ImageDraw.Draw(mask))
    if blur:
        mask = mask.filter(ImageFilter.GaussianBlur(S(blur)))
    bbox = mask.getbbox()
    if not bbox:
        return
    crop = mask.crop(bbox)
    if alpha < 255:
        crop = crop.point(lambda v: v * alpha // 255)
    fill = gradient(crop.size, c1, c2 or c1, angle).convert("RGBA")
    fill.putalpha(crop)
    layer = Image.new("RGBA", target.size, (0, 0, 0, 0))
    layer.paste(fill, bbox[:2])
    target.alpha_composite(layer)

def ell(cx, cy, rx, ry):
    return lambda d: d.ellipse([S(cx - rx), S(cy - ry), S(cx + rx), S(cy + ry)], fill=255)

def rrect(x0, y0, x1, y1, r):
    return lambda d: d.rounded_rectangle([S(x0), S(y0), S(x1), S(y1)], radius=S(r), fill=255)

def poly(pts):
    return lambda d: d.polygon([(S(x), S(y)) for x, y in pts], fill=255)

def stroke_line(pts, w):
    def f(d):
        P = [(S(x), S(y)) for x, y in pts]
        d.line(P, fill=255, width=S(w), joint="curve")
        for x, y in (P[0], P[-1]):
            d.ellipse([x - S(w) / 2, y - S(w) / 2, x + S(w) / 2, y + S(w) / 2], fill=255)
    return f

def bezier(p0, p1, p2, p3, n=80):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1-t)**3*p0[0] + 3*(1-t)**2*t*p1[0] + 3*(1-t)*t**2*p2[0] + t**3*p3[0]
        y = (1-t)**3*p0[1] + 3*(1-t)**2*t*p1[1] + 3*(1-t)*t**2*p2[1] + t**3*p3[1]
        pts.append((x, y))
    return pts

def arrowhead(tip, direction, size):
    dx, dy = direction; n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
    px, py = -dy, dx
    bx, by = tip[0] - dx * size, tip[1] - dy * size
    return poly([tip, (bx + px * size * 0.6, by + py * size * 0.6), (bx - px * size * 0.6, by - py * size * 0.6)])

# ---------------------------------------------------------------- background
paint(canvas, lambda d: d.rectangle([0, 0, S(W), S(H)], fill=255), (36, 50, 67), NAVY2, angle=90)
# faint blueprint grid
for gx in range(0, W + 1, 100):
    paint(canvas, lambda d, gx=gx: d.rectangle([S(gx), 0, S(gx + 2), S(H)], fill=255), CREAM, alpha=10)
for gy in range(0, H + 1, 100):
    paint(canvas, lambda d, gy=gy: d.rectangle([0, S(gy), S(W), S(gy + 2)], fill=255), CREAM, alpha=10)
# concentric rings behind the pages
def ring(cx, cy, r, w, c, a):
    def f(d):
        d.ellipse([S(cx - r), S(cy - r), S(cx + r), S(cy + r)], fill=255)
        d.ellipse([S(cx - r + w), S(cy - r + w), S(cx + r - w), S(cy + r - w)], fill=0)
    paint(canvas, f, c, alpha=a)
for r, a in [(330, 120), (470, 70), (610, 40)]:
    ring(2000, 650, r, 3, OCHRE_L, a)
paint(canvas, ell(2000, 650, 250, 250), OCHRE, alpha=22, blur=30)

# ---------------------------------------------------------------- stacked manuscript pages
def page_layer(x0, y0, x1, y1, angle, body=False):
    pg = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    paint(pg, rrect(x0, y0, x1, y1, 14), CREAM, CREAM_D, angle=120)
    if body:
        paint(pg, rrect(x0 + 50, y0 + 60, x0 + 280, y0 + 86, 12), NAVY)
        for y, frac, c in [(130, .92, NAVY), (166, .80, NAVY), (202, .88, NAVY), (268, .70, CORAL),
                           (304, .86, NAVY), (340, .60, NAVY), (480, .84, NAVY), (516, .66, NAVY), (552, .78, NAVY)]:
            paint(pg, rrect(x0 + 50, y0 + y, x0 + 50 + (x1 - x0 - 100) * frac, y0 + y + 14, 7), c,
                  alpha=110 if c == NAVY else 255)
        paint(pg, rrect(x0 + 40, y0 + 255, x0 + 360, y0 + 294, 10), CORAL_L, alpha=70)
        paint(pg, stroke_line(bezier((x0 + 75, y0 + 450), (x0 + 100, y0 + 370), (x0 + 112, y0 + 460), (x0 + 138, y0 + 392)), 7), TEAL)
        paint(pg, stroke_line([(x0 + 170, y0 + 420), (x0 + 190, y0 + 445), (x0 + 215, y0 + 385), (x0 + 340, y0 + 385)], 7), TEAL)
        paint(pg, stroke_line([(x1 - 80, y0 + 290), (x1 - 62, y0 + 312), (x1 - 32, y0 + 266)], 9), TEAL)
    pg = pg.rotate(angle, resample=Image.BICUBIC, center=(S((x0 + x1) / 2), S((y0 + y1) / 2)))
    shadow = pg.split()[3].filter(ImageFilter.GaussianBlur(S(16)))
    sh = Image.new("RGBA", canvas.size, (8, 14, 22, 0)); sh.putalpha(shadow.point(lambda v: v * 110 // 255))
    canvas.alpha_composite(sh, (S(14), S(22)))
    canvas.alpha_composite(pg)

page_layer(1700, 250, 2160, 930, -9)
page_layer(1790, 235, 2250, 915, -3)
page_layer(1880, 230, 2400, 940, 3, body=True)

# ---------------------------------------------------------------- pipeline: research -> review -> writing
PY_ = 1210
xs = [1650, 2050, 2450]
paint(canvas, rrect(xs[0], PY_ - 3, xs[2], PY_ + 3, 3), CREAM, alpha=120)
for a_, b_ in [(xs[0], xs[1]), (xs[1], xs[2])]:
    paint(canvas, arrowhead((b_ - 52, PY_), (1, 0), 30), CREAM)
for x, (fill, rim) in zip(xs, [(TEAL, TEAL_L), (CORAL, CORAL_L), (OCHRE, OCHRE_L)]):
    paint(canvas, ell(x, PY_, 52, 52), fill, alpha=70)
    ring(x, PY_, 52, 5, rim, 255)
    paint(canvas, ell(x, PY_, 18, 18), rim)
# gate marker: small check inside middle node ring
paint(canvas, stroke_line([(xs[1] - 14, PY_ + 2), (xs[1] - 3, PY_ + 14), (xs[1] + 17, PY_ - 12)], 7), NAVY)

# ---------------------------------------------------------------- finish: grain
img = canvas.convert("RGB").resize((W, H), Image.LANCZOS)
a = np.asarray(img).astype(np.float32)
lum = a.mean(axis=2, keepdims=True) / 255.0
a += rng.normal(0, 7, (H, W, 1)).astype(np.float32) * (0.6 + 0.4 * lum)
out = Image.fromarray(a.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.3))
out.save("/Users/ufukkeskin/Project/presentation/source/title_illus.png")
out.resize((W // 2, H // 2), Image.LANCZOS).save("/tmp/title_preview.png")
print("ok")
