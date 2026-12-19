#!/usr/bin/env python3
"""يبني شعار الشفافية والأيقونة وصورة المشاركة من الشعار الرسمي."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, os

SRC = "/downloads/image-979653a9.png"
INK = (10, 26, 56)          # --ink
GOLD = (227, 192, 119)
GOLD_D = (142, 111, 40)
IVORY = (248, 244, 234)
OUT = os.path.dirname(os.path.abspath(__file__))

def knockout(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(np.float32)
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    alpha = np.clip((lum - 24.0) / 168.0, 0, 1) ** 0.85
    mx = a.max(axis=2, keepdims=True)
    scale = np.clip(238.0 / np.maximum(mx, 1.0), 1.0, 3.0)
    rgb = np.clip(a * scale, 0, 255)
    out = np.dstack([rgb, alpha * 255]).astype(np.uint8)
    img = Image.fromarray(out, "RGBA")
    x0, y0, x1, y1 = img.split()[3].point(lambda v: 255 if v > 150 else 0).getbbox()
    x0, y0 = max(0, x0 - 5), max(0, y0 - 5)
    x1, y1 = min(img.width, x1 + 5), min(img.height, y1 + 5)
    return img.crop((x0, y0, x1, y1))

logo = knockout(SRC)
lw, lh = logo.size
print("logo trimmed", logo.size)

# نضيف هامشًا صغيرًا حول الحروف
pad = int(lh * 0.06)
canvas = Image.new("RGBA", (lw + 2 * pad, lh + 2 * pad), (0, 0, 0, 0))
canvas.paste(logo, (pad, pad), logo)
logo = canvas
def flat(im, rgb=(233, 200, 126)):
    a = np.asarray(im).copy()
    a[..., 0], a[..., 1], a[..., 2] = rgb
    return Image.fromarray(a, "RGBA")

mark = flat(logo)
web = mark.resize((400, int(mark.height * 400 / mark.width)), Image.LANCZOS).quantize(colors=64, method=Image.FASTOCTREE)
web.save(f"{OUT}/img/logo.png", optimize=True)
print("img/logo.png", web.size, os.path.getsize(f"{OUT}/img/logo.png"))

def plate(size, radius, logo_w_frac, bg=INK, border=GOLD):
    w, h = size
    im = Image.new("RGBA", (w * 4, h * 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * 4 - 1, h * 4 - 1], radius=radius * 4, fill=bg)
    lw2 = int(w * 4 * logo_w_frac)
    lh2 = int(logo.height * lw2 / logo.width)
    lg = mark.resize((lw2, lh2), Image.LANCZOS)
    im.paste(lg, ((w * 4 - lw2) // 2, (h * 4 - lh2) // 2), lg)
    d.rounded_rectangle([2, 2, w * 4 - 3, h * 4 - 3], radius=radius * 4, outline=border + (150,), width=3)
    return im.resize((w, h), Image.LANCZOS)

plate((512, 512), 110, 0.80).save(f"{OUT}/img/favicon-512.png")
plate((180, 180), 40, 0.78).save(f"{OUT}/img/apple-touch-icon.png")
plate((32, 32), 7, 0.84).save(f"{OUT}/img/favicon-32.png")
print("favicons ok")

# ---------- صورة المشاركة 1200×630
W, H = 1200, 630
og = Image.new("RGB", (W, H), INK)
d = ImageDraw.Draw(og)
# تدرّج خفيف
grad = Image.new("L", (1, H))
for y in range(H):
    grad.putpixel((0, y), int(255 * (1 - y / H) * 0.10))
og = Image.composite(Image.new("RGB", (W, H), (28, 58, 110)), og, grad.resize((W, H)))
d = ImageDraw.Draw(og)
d.rectangle([26, 26, W - 27, H - 27], outline=GOLD_D, width=2)
d.rectangle([36, 36, W - 37, H - 37], outline=(142, 111, 40, 90), width=1)

lh3 = 252
lw3 = int(logo.width * lh3 / logo.height)
lg = logo.resize((lw3, lh3), Image.LANCZOS)
og.paste(lg, ((W - lw3) // 2, 74), lg)

def font(name, size):
    return ImageFont.truetype(f"{OUT}/fonts/{name}", size)

def center(txt, f, y, fill):
    d.text((W // 2, y), txt, font=f, fill=fill, anchor="ma", direction="rtl", language="ar")

ry = 372
d.line([(W // 2 - 170, ry), (W // 2 + 170, ry)], fill=GOLD, width=2)
d.ellipse([W // 2 - 5, ry - 4, W // 2 + 5, ry + 6], fill=GOLD)
center("الموقع الرسمي للبرنامج", font("NotoKufiArabic-SemiBold.ttf", 25), 394, GOLD)
center("مسابقة القرآن الكريم لاكتشاف المواهب الشابة", font("Amiri-Regular.ttf", 46), 430, IVORY)
center("وزارة الأوقاف المصرية · الشركة المتحدة للخدمات الإعلامية", font("NotoKufiArabic-Regular.ttf", 23), 498, (201, 211, 230))
d.text((W // 2, 572), "xdeebx1.github.io/dawlat-al-tilawa", font=font("NotoKufiArabic-Regular.ttf", 21), fill=GOLD, anchor="mm")
og.save(f"{OUT}/img/og.png", optimize=True)
print("img/og.png", os.path.getsize(f"{OUT}/img/og.png"))
og.resize((600, 315), Image.LANCZOS).save(f"{OUT}/og_preview.png")
