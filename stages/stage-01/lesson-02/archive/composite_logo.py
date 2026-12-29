#!/usr/bin/env python3
"""Composite the exact canonical Academy logo onto Emmanuel Corels's left chest and build side-by-side inspection sheets."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

BASE = Path("/workspace/ai-agents-2027/lesson02")
CANON = Path("/workspace/eca-bot-hub/shared/assets/eca_logo_canonical.png")
src = Image.open(CANON).convert("RGBA")
bbox = src.getbbox()
logo = src.crop(bbox)
LW, LH = logo.size
m4 = Image.new("L", (LW * 4, LH * 4), 0)
ImageDraw.Draw(m4).ellipse((2, 2, LW * 4 - 3, LH * 4 - 3), fill=255)
mask = m4.resize((LW, LH), Image.LANCZOS)
# combine with existing alpha
alpha = logo.split()[3]
mask = Image.fromarray(__import__("numpy").minimum(__import__("numpy").array(mask), __import__("numpy").array(alpha)).astype("uint8"))

def place(src_path, dst, cx, cy, h):
    im = Image.open(src_path).convert("RGBA")
    th = h
    tw = int(round(th * LW / LH))
    lg = logo.resize((tw, th), Image.LANCZOS)
    mk = mask.resize((tw, th), Image.LANCZOS)
    x = int(round(cx - tw / 2)); y = int(round(cy - th / 2))
    im.paste(lg, (x, y), mk)
    im.convert("RGB").save(dst, quality=95)
    return im.convert("RGB"), (x, y, tw, th)

im16, b16 = place(BASE / "thumb_16x9_fixed.jpg", BASE / "thumb_16x9.jpg", 432, 478, 84)
im9, b9 = place(BASE / "thumb_9x16_raw.jpg", BASE / "thumb_9x16.jpg", 505, 935, 92)
im16.save(BASE / "thumbnail_4k.jpg", quality=95)
im9.save(BASE / "thumbnail_short.jpg", quality=95)

def crop_around(im, box, pad):
    x, y, w, h = box
    side = max(w, h) + pad * 2
    cx, cy = x + w // 2, y + h // 2
    return im.crop((max(0, cx - side // 2), max(0, cy - side // 2), min(im.width, cx + side // 2), min(im.height, cy + side // 2)))

P = 360
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
p_canon = Image.new("RGB", (P, P), (18, 22, 30))
c_fit = logo.copy(); c_fit.thumbnail((P - 24, P - 24), Image.LANCZOS)
p_canon.paste(c_fit, ((P - c_fit.width) // 2, (P - c_fit.height) // 2), mask.resize(c_fit.size, Image.LANCZOS))
p16 = crop_around(im16, b16, 30).resize((P, P), Image.LANCZOS)
p9 = crop_around(im9, b9, 30).resize((P, P), Image.LANCZOS)
out = Image.new("RGB", (P * 3 + 40, P + 56), (12, 16, 24)); dr = ImageDraw.Draw(out)
for i, (pnl, lbl) in enumerate(zip([p_canon, p16, p9], ["Canonical ECA Logo", "16:9 Thumb Left Chest", "9:16 Short Left Chest"])):
    x0 = 10 + i * (P + 10); out.paste(pnl, (x0, 44)); dr.text((x0 + 12, 12), lbl, font=font, fill=(248, 250, 252))
(BASE / "qa/inspect").mkdir(parents=True, exist_ok=True)
out.save(BASE / "qa/inspect/logo_side_by_side.jpg", quality=95)

port = Image.open("/workspace/eca-bot-hub/shared/assets/emmanuel_portrait_canonical.png").convert("RGB")
pw, ph = port.size
p_face = port.crop((int(pw * 0.22), int(ph * 0.04), int(pw * 0.78), int(ph * 0.58))).resize((P, P), Image.LANCZOS)
f16 = im16.crop((225, 0, 475, 250)).resize((P, P), Image.LANCZOS)
f9 = im9.crop((255, 535, 565, 845)).resize((P, P), Image.LANCZOS)
fo = Image.new("RGB", (P * 3 + 40, P + 56), (12, 16, 24)); fd = ImageDraw.Draw(fo)
for i, (pnl, lbl) in enumerate(zip([p_face, f16, f9], ["Canonical Portrait", "16:9 Thumb Face", "9:16 Short Face"])):
    x0 = 10 + i * (P + 10); fo.paste(pnl, (x0, 44)); fd.text((x0 + 12, 12), lbl, font=font, fill=(248, 250, 252))
fo.save(BASE / "qa/inspect/face_side_by_side.jpg", quality=95)
print("logo boxes", b16, b9)
