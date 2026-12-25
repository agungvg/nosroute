"""Premium glossy coin logo for NosRoute (PIL only, deterministic)."""
import math, pathlib
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 1024
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img, "RGBA")
cx = cy = S // 2
# coin body: radial gold->deep green via concentric rings
for r in range(470, 0, -2):
    t = r / 470
    col = (int(18 + 210 * (1 - t) ** 1.6), int(64 + 160 * (1 - t) ** 1.3), int(44 + 60 * (1 - t)), 255)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
# rim + inner ring
d.ellipse([cx-470, cy-470, cx+470, cy+470], outline=(255, 226, 150, 255), width=14)
d.ellipse([cx-408, cy-408, cx+408, cy+408], outline=(255, 240, 190, 200), width=5)
d.ellipse([cx-392, cy-392, cx+392, cy+392], outline=(10, 60, 42, 160), width=3)
# reeded edge ticks
for i in range(72):
    a = 2 * math.pi * i / 72
    x1, y1 = cx + 438*math.cos(a), cy + 438*math.sin(a)
    x2, y2 = cx + 462*math.cos(a), cy + 462*math.sin(a)
    d.line([x1, y1, x2, y2], fill=(255, 232, 170, 170), width=5)
# route path: three nodes + polyline (the router mark)
nodes = [(cx-215, cy+150), (cx-40, cy-40), (cx+225, cy-185)]
d.line(nodes, fill=(255, 246, 214, 255), width=34, joint="curve")
d.line(nodes, fill=(16, 92, 62, 255), width=14, joint="curve")
for (x, y), rr in zip(nodes, (62, 76, 92)):
    d.ellipse([x-rr, y-rr, x+rr, y+rr], fill=(255, 214, 110, 255), outline=(255, 250, 225, 255), width=8)
    d.ellipse([x-rr//3, y-rr//3, x+rr//3, y+rr//3], fill=(12, 84, 56, 255))
# gloss highlight
gloss = Image.new("RGBA", (S, S), (0, 0, 0, 0))
gd = ImageDraw.Draw(gloss)
gd.ellipse([cx-430, cy-500, cx+180, cy-60], fill=(255, 255, 255, 88))
gloss = gloss.filter(ImageFilter.GaussianBlur(70))
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).ellipse([cx-470, cy-470, cx+470, cy+470], fill=255)
img.paste(Image.alpha_composite(img, gloss), (0, 0), mask)
# wordmark
d = ImageDraw.Draw(img, "RGBA")
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 118)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
except Exception:
    font = small = ImageFont.load_default()
d.text((cx, cy+268), "NOSROUTE", font=font, anchor="mm", fill=(255, 248, 220, 255),
       stroke_width=3, stroke_fill=(8, 52, 36, 255))
d.text((cx, cy+345), "GPU ROUTER · NOSANA", font=small, anchor="mm", fill=(214, 245, 224, 235))
out = pathlib.Path(__file__).resolve().parents[1] / "assets"
out.mkdir(exist_ok=True)
img.save(out / "logo.png")
img.resize((256, 256), Image.LANCZOS).save(out / "logo-256.png")
print("logo", (out / "logo.png").stat().st_size)
