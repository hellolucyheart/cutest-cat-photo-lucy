#!/usr/bin/env python3
"""Mochi the kitten — a cute cat portrait drawn from scratch with Pillow.

Draws one 1024x1024 illustration of a ginger kitten (big head, huge eyes,
pink toe beans, yarn ball) and writes it to /output/entry.png (or
$MAKEFUN_OUTPUT_DIR/entry.png). Pure drawing code: no photos, no network,
no downloaded assets. Pillow is used from the system install when present,
otherwise from the vendored wheel in vendor/ (same pattern as the News
Image entry: the wheel is extracted to a temp dir at runtime).
"""

import hashlib
import os
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _ensure_pillow():
    try:
        import PIL  # noqa: F401
        return
    except ImportError:
        pass
    wheel = next(HERE.glob("vendor/pillow-*.whl"), None)
    if wheel is None:
        raise SystemExit("Pillow not installed and no vendored wheel found")
    tmp = Path(tempfile.mkdtemp(prefix="pillow-"))
    with zipfile.ZipFile(wheel) as zf:
        zf.extractall(tmp)
    sys.path.insert(0, str(tmp))


_ensure_pillow()

from PIL import Image, ImageDraw, ImageFont  # noqa: E402


# ---------------------------------------------------------------- palette
CREAM_TOP = (255, 246, 232)
CREAM_BOT = (255, 224, 186)
GLOW = (255, 214, 160)
GINGER = (242, 166, 90)
GINGER_DARK = (224, 132, 52)
GINGER_LIGHT = (250, 196, 130)
STRIPE = (205, 110, 38)
CREAM_FUR = (255, 241, 220)
PINK_EAR = (247, 168, 184)
PINK_NOSE = (232, 106, 122)
PINK_BEAN = (244, 130, 148)
BROWN = (96, 58, 32)
BROWN_SOFT = (122, 80, 48)
EYE_AMBER = (214, 138, 32)
EYE_GREEN = (96, 160, 90)
YARN = (217, 79, 79)
YARN_DARK = (178, 52, 52)
WHITE = (255, 255, 255)

S = 2  # supersample factor; we draw at 2048 and downscale to 1024


def _font(name, size):
    return ImageFont.truetype(str(HERE / "fonts" / name), size)


def _rr(draw, box, radius, **kw):
    draw.rounded_rectangle(box, radius=radius, **kw)


def _ellipse(draw, cx, cy, rx, ry, **kw):
    draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], **kw)


def _arc(draw, box, start, end, **kw):
    draw.arc(box, start, end, **kw)


def draw_background(img):
    """Warm cream gradient, soft glow behind the kitten, faint bokeh dots."""
    w, h = img.size
    base = Image.new("RGB", (w, h))
    top = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(h - 1, 1)
        px = tuple(int(CREAM_TOP[i] + (CREAM_BOT[i] - CREAM_TOP[i]) * t)
                   for i in range(3))
        top.putpixel((0, y), px)
    base = top.resize((w, h))
    glow = Image.new("L", (w, h), 0)
    gd = ImageDraw.Draw(glow)
    gd.ellipse([w * 0.18, h * 0.10, w * 0.82, h * 0.78], fill=90)
    glow = glow.filter(__import__("PIL.ImageFilter", fromlist=["GaussianBlur"]).GaussianBlur(180))
    warm = Image.new("RGB", (w, h), GLOW)
    base = Image.composite(warm, base, glow)
    d = ImageDraw.Draw(base, "RGBA")
    dots = [
        (0.10, 0.16, 26, 255, 255, 255, 60), (0.88, 0.12, 20, 255, 255, 255, 70),
        (0.93, 0.42, 14, 255, 220, 180, 60), (0.06, 0.55, 16, 255, 255, 255, 55),
        (0.16, 0.86, 18, 255, 255, 255, 50), (0.84, 0.88, 22, 255, 255, 255, 55),
        (0.30, 0.07, 12, 255, 255, 255, 60), (0.68, 0.05, 15, 255, 255, 255, 60),
    ]
    for fx, fy, r, cr, cg, cb, a in dots:
        _ellipse(d, int(fx * w), int(fy * h), r * S, r * S, fill=(cr, cg, cb, a))
    return base


def draw_yarn(d, cx, cy, r):
    """A red ball of yarn with loose thread curling away."""
    _ellipse(d, cx, cy, r, r, fill=YARN)
    for k in range(5):
        a = 200 + k * 32
        _arc(d, [cx - r, cy - r + k * r // 5, cx + r, cy + r + k * r // 5],
             a, a + 150, fill=YARN_DARK, width=7 * S)
    _arc(d, [cx - r, cy - r, cx + r, cy + r], 250, 330, fill=YARN_DARK, width=7 * S)
    # loose thread curling up-left
    pts = []
    for i in range(40):
        t = i / 39
        x = cx - r - int(t * 150 * S) + int(30 * S * t * t)
        y = cy - r * 0.4 - int(60 * S * t) + int(50 * S * (t ** 2))
        pts.append((x, y))
    d.line(pts, fill=YARN_DARK, width=6 * S, joint="curve")
    _ellipse(d, pts[-1][0], pts[-1][1], 9 * S, 9 * S, fill=YARN_DARK)


def draw_butterfly(d, cx, cy, s):
    """Small orange butterfly, wings tilted, top-right of the frame."""
    wing = (250, 170, 90)
    wing2 = (244, 140, 60)
    d.polygon([(cx, cy), (cx - s, cy - s * 0.9), (cx - s * 1.1, cy + s * 0.2)],
              fill=wing)
    d.polygon([(cx, cy), (cx + s, cy - s * 0.9), (cx + s * 1.1, cy + s * 0.2)],
              fill=wing2)
    d.polygon([(cx, cy), (cx - s * 0.8, cy + s * 0.7), (cx - s * 0.3, cy + s * 0.9)],
              fill=wing2)
    d.polygon([(cx, cy), (cx + s * 0.8, cy + s * 0.7), (cx + s * 0.3, cy + s * 0.9)],
              fill=wing)
    d.line([(cx, cy - s * 0.2), (cx - s * 0.35, cy - s * 1.15)], fill=BROWN, width=4 * S)
    d.line([(cx, cy - s * 0.2), (cx + s * 0.35, cy - s * 1.15)], fill=BROWN, width=4 * S)
    _ellipse(d, cx, cy, s * 0.16, s * 0.55, fill=BROWN)


def draw_eye(d, cx, cy, rx, ry, flip=False):
    """One huge glossy kitten eye: amber iris, big pupil, sparkle."""
    _ellipse(d, cx, cy, rx, ry, fill=WHITE)
    _ellipse(d, cx, cy, int(rx * 0.82), int(ry * 0.86), fill=EYE_AMBER)
    _ellipse(d, cx, cy, int(rx * 0.55), int(ry * 0.60), fill=EYE_GREEN)
    _ellipse(d, cx, cy + int(ry * 0.06), int(rx * 0.34), int(ry * 0.52), fill=(30, 22, 16))
    # sparkle highlights
    hx = cx - int(rx * 0.28) if not flip else cx + int(rx * 0.28)
    _ellipse(d, hx, cy - int(ry * 0.34), int(rx * 0.20), int(ry * 0.22), fill=WHITE)
    _ellipse(d, cx + int(rx * 0.30), cy + int(ry * 0.30),
             int(rx * 0.10), int(ry * 0.11), fill=WHITE)


def draw_kitten(d, w, h):
    """The kitten: sitting, facing the viewer, paws up with toe beans."""
    cx = w // 2
    # --- body (sitting loaf, cream belly)
    _ellipse(d, cx, h - 230 * S, 330 * S, 250 * S, fill=GINGER)
    _ellipse(d, cx, h - 190 * S, 215 * S, 185 * S, fill=CREAM_FUR)
    # --- back paws peeking at the base
    _ellipse(d, cx - 250 * S, h - 100 * S, 95 * S, 42 * S, fill=GINGER)
    _ellipse(d, cx + 250 * S, h - 100 * S, 95 * S, 42 * S, fill=GINGER)
    # --- ears
    for sgn in (-1, 1):
        ex = cx + sgn * 235 * S
        ey = 430 * S
        d.polygon([(ex - 95 * S, ey + 95 * S), (ex - 55 * S, ey - 120 * S),
                   (ex + 105 * S, ey + 40 * S)], fill=GINGER)
        d.polygon([(ex - 55 * S, ey + 70 * S), (ex - 35 * S, ey - 70 * S),
                   (ex + 62 * S, ey + 28 * S)], fill=PINK_EAR)
        # ear stripes
        d.line([(ex - 78 * S, ey + 30 * S), (ex - 30 * S, ey + 60 * S)],
               fill=STRIPE, width=10 * S)
        d.line([(ex - 70 * S, ey - 5 * S), (ex - 22 * S, ey + 28 * S)],
               fill=STRIPE, width=10 * S)
    # --- head
    _ellipse(d, cx, 640 * S, 330 * S, 300 * S, fill=GINGER)
    # forehead stripes
    for dx, tilt in ((-70, -18), (0, 0), (70, 18)):
        d.line([(cx + dx * S - tilt * S, 380 * S), (cx + dx * S + tilt * S, 470 * S)],
               fill=STRIPE, width=16 * S)
    # cheek fluff
    _ellipse(d, cx - 300 * S, 760 * S, 55 * S, 42 * S, fill=GINGER_LIGHT)
    _ellipse(d, cx + 300 * S, 760 * S, 55 * S, 42 * S, fill=GINGER_LIGHT)
    # --- muzzle area
    _ellipse(d, cx, 800 * S, 150 * S, 105 * S, fill=CREAM_FUR)
    # --- eyes (huge, the star of the picture)
    draw_eye(d, cx - 135 * S, 600 * S, 92 * S, 104 * S)
    draw_eye(d, cx + 135 * S, 600 * S, 92 * S, 104 * S, flip=True)
    # --- blush
    _ellipse(d, cx - 215 * S, 745 * S, 42 * S, 26 * S, fill=(247, 150, 150))
    _ellipse(d, cx + 215 * S, 745 * S, 42 * S, 26 * S, fill=(247, 150, 150))
    # --- nose + mouth
    d.polygon([(cx - 34 * S, 745 * S), (cx + 34 * S, 745 * S), (cx, 795 * S)],
              fill=PINK_NOSE)
    _arc(d, [cx - 55 * S, 790 * S, cx, 845 * S], 10, 170, fill=BROWN_SOFT, width=7 * S)
    _arc(d, [cx, 790 * S, cx + 55 * S, 845 * S], 10, 170, fill=BROWN_SOFT, width=7 * S)
    d.line([(cx, 795 * S), (cx, 815 * S)], fill=BROWN_SOFT, width=7 * S)
    # --- whiskers
    for sgn in (-1, 1):
        for k, (dy, droop) in enumerate(((-20, -30), (10, 5), (40, 45))):
            y0 = 770 * S + dy * S
            d.line([(cx + sgn * 130 * S, y0),
                    (cx + sgn * 320 * S, y0 + droop * S)],
                   fill=(150, 105, 70), width=5 * S)
    # --- front paws raised with toe beans
    for sgn in (-1, 1):
        px = cx + sgn * 205 * S
        py = h - 170 * S
        _ellipse(d, px, py, 105 * S, 88 * S, fill=GINGER)
        _ellipse(d, px, py + 18 * S, 78 * S, 55 * S, fill=CREAM_FUR)
        # toe beans: one big pad + three little toes
        _ellipse(d, px, py + 30 * S, 30 * S, 20 * S, fill=PINK_BEAN)
        for tx in (-38, 0, 38):
            _ellipse(d, px + tx * S, py - 6 * S, 13 * S, 16 * S, fill=PINK_BEAN)


def draw_caption(d, w, h):
    """Soft pill banner with the kitten's hello to the judge."""
    font = _font("DejaVuSans-Bold.ttf", 54 * S)
    text = "Hi, I'm Mochi!"
    bbox = d.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    pad_x, pad_y = 46 * S, 22 * S
    bx0 = (w - tw) // 2 - pad_x
    bx1 = (w + tw) // 2 + pad_x
    by0 = 60 * S
    by1 = by0 + (bbox[3] - bbox[1]) + pad_y * 2
    _rr(d, [bx0, by0, bx1, by1], radius=48 * S,
        fill=(255, 251, 244, 235), outline=(232, 180, 120, 255), width=4 * S)
    d.text(((w - tw) // 2 - bbox[0], by0 + pad_y - bbox[1]), text,
           font=font, fill=(122, 72, 40, 255))


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"

    big = draw_background(Image.new("RGB", (1024 * S, 1024 * S)))
    d = ImageDraw.Draw(big, "RGBA")
    w, h = big.size
    draw_yarn(d, int(w * 0.13), int(h * 0.88), 78 * S)
    draw_butterfly(d, int(w * 0.82), int(h * 0.20), 34 * S)
    draw_kitten(d, w, h)
    draw_caption(d, w, h)

    img = big.resize((1024, 1024), Image.LANCZOS).convert("RGB")
    img.save(out_path, "PNG", optimize=True)
    data = out_path.read_bytes()
    print(f"wrote {out_path} {len(data)} bytes "
          f"sha256={hashlib.sha256(data).hexdigest()} size={img.size}")


if __name__ == "__main__":
    main()
