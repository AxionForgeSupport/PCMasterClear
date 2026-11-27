"""Genera el icono (destello sobre círculo degradado) en assets/icon.ico."""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

out_dir = sys.argv[1] if len(sys.argv) > 1 else "assets"
os.makedirs(out_dir, exist_ok=True)
S = 512
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
grad = Image.new("RGBA", (S, S))
gd = ImageDraw.Draw(grad)
for y in range(S):
    t = y / S
    r = int(124 + (47 - 124) * t)
    g = int(92 + (211 - 92) * t)
    b = int(255 + (155 - 255) * t)
    gd.line([(0, y), (S, y)], fill=(r, g, b, 255))
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle([16, 16, S - 16, S - 16], radius=120, fill=255)
img.paste(grad, (0, 0), mask)


def star(cx, cy, R, r, n=4, rot=-math.pi / 2):
    pts = []
    for i in range(n * 2):
        a = rot + i * math.pi / n
        rad = R if i % 2 == 0 else r
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    return pts


glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
ImageDraw.Draw(glow).polygon(star(240, 270, 190, 46), fill=(255, 255, 255, 160))
glow = glow.filter(ImageFilter.GaussianBlur(18))
img.alpha_composite(glow)
d = ImageDraw.Draw(img)
d.polygon(star(240, 270, 180, 40), fill=(255, 255, 255, 255))
d.polygon(star(385, 130, 70, 16), fill=(255, 255, 255, 235))
d.polygon(star(390, 390, 42, 10), fill=(255, 255, 255, 210))
img.save(os.path.join(out_dir, "icon.png"))
img.save(os.path.join(out_dir, "icon.ico"), sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("ok")
