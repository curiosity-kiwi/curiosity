#!/usr/bin/env python3
"""Generate responsive WebP + JPEG derivatives for curiosity.kiwi.

Run once; the outputs are committed. No build step ships with the site.
"""
from PIL import Image, ImageOps
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "Images"
OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(parents=True, exist_ok=True)

HERO = SRC / "Justin Flitter - 2026 AI Roadshow - Wellington.jpg"
FACE = SRC / "Justin Flitter.jpg"


def emit(img, w, h, stem, webp_q, jpg_q):
    """Resize to exactly w×h (cover-crop) and write .webp + .jpg."""
    im = ImageOps.fit(img, (w, h), method=Image.LANCZOS, centering=(0.5, 0.5))
    im = im.convert("RGB")
    wp = OUT / f"{stem}-{w}.webp"
    jp = OUT / f"{stem}-{w}.jpg"
    im.save(wp, "WEBP", quality=webp_q, method=6)
    im.save(jp, "JPEG", quality=jpg_q, optimize=True, progressive=True)
    return wp, jp


def report(paths):
    for p in paths:
        print(f"  {p.name:34s} {p.stat().st_size/1024:7.1f} KB")


# --- Hero: 3:2 stage shot. Dark frames compress very well. ---
hero = Image.open(HERO)
print(f"hero source {hero.size[0]}x{hero.size[1]}")
made = []
for w in (640, 960, 1280, 1600, 2000):
    h = round(w * 2 / 3)
    made += list(emit(hero, w, h, "stage", webp_q=70, jpg_q=72))
report(made)

# --- Portrait: square headshot. ---
face = Image.open(FACE)
print(f"portrait source {face.size[0]}x{face.size[1]}")
made = []
for w in (320, 480, 640):
    made += list(emit(face, w, w, "justin", webp_q=80, jpg_q=82))
report(made)

# --- Social preview: 1200x630 from the hero. ---
og = ImageOps.fit(hero, (1200, 630), method=Image.LANCZOS, centering=(0.35, 0.5))
og.convert("RGB").save(OUT / "og.jpg", "JPEG", quality=80, optimize=True, progressive=True)
print(f"  og.jpg{'':28s} {(OUT/'og.jpg').stat().st_size/1024:7.1f} KB")
