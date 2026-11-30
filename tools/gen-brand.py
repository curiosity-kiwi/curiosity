#!/usr/bin/env python3
"""Generate the Curiosity logo and icon set into brand/ (and the site root icons).

The mark: an open ring that reads as a "C" and as a lens, with a gold point of
focus that leans toward the opening. The wordmark: "Curiosity" in Geist 800,
outlined to paths, tight tracking to match the site's headings, with both
tittles in gold so the wordmark carries the same dot as the mark.

Requires: fontTools (pip install fonttools brotli), Pillow, Google Chrome.
Run from the repo root:  python3 tools/gen-brand.py
Geist is (c) Vercel, SIL Open Font License 1.1. Only used at build time.
"""
from pathlib import Path
import subprocess, tempfile, io, json, shutil

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.recordingPen import RecordingPen, DecomposingRecordingPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "brand"
FONT = ROOT / "tools" / "fonts" / "Geist-latin.woff2"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

INK, PAPER, GOLD = "#070B12", "#F3F6FA", "#FFC300"
GOLD_DEEP = "#D9A000"  # gold for light backgrounds, where #FFC300 washes out

# ---------------------------------------------------------------- mark
# 100-unit grid. Ring centre (50,50), radius 29, stroke 11, round caps,
# opening of +-42 degrees facing right. Dot r=10.5, nudged 3 units toward
# the opening: curiosity looks outward.
RING = "M71.55 69.4A29 29 0 1 1 71.55 30.6"
DOT = (53, 50, 10.5)


def mark_group(ring, dot, x=0, y=0, s=1.0):
    cx, cy, r = DOT
    return (f'<g transform="translate({x:g} {y:g}) scale({s:g})">'
            f'<path d="{RING}" fill="none" stroke="{ring}" stroke-width="11" stroke-linecap="round"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{dot}"/></g>')


def svg(w, h, body, label="Curiosity"):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" '
            f'width="{w:g}" height="{h:g}" role="img" aria-label="{label}">'
            f'<title>{label}</title>{body}</svg>\n')


def tile(size, radius_ratio, mark_ratio, bg=INK, ring=PAPER, dot=GOLD):
    """Square app tile with the mark centred (optically: ring centre, not dot)."""
    s = size * mark_ratio / 100
    off = (size - 100 * s) / 2
    rx = size * radius_ratio
    bgel = f'<rect width="{size}" height="{size}" rx="{rx:g}" fill="{bg}"/>' if bg else ""
    return svg(size, size, bgel + mark_group(ring, dot, off, off, s))

# ---------------------------------------------------------------- wordmark
TRACK = -32  # units per 1000 em, a touch looser than the site's -38 for logo use


def wordmark_paths():
    f = TTFont(FONT)
    f = instantiateVariableFont(f, {"wght": 800})
    gs = f.getGlyphSet()
    cmap = f.getBestCmap()
    hmtx = f["hmtx"]
    text = "Curıosıty"  # dotless i; tittles drawn separately in gold
    i_name = cmap[ord("i")]
    di_name = cmap[0x131]

    # Pull the tittle contour out of the regular "i": the contour sitting highest.
    rec = DecomposingRecordingPen(gs); gs[i_name].draw(rec)
    contours, cur = [], []
    for op, args in rec.value:
        cur.append((op, args))
        if op in ("closePath", "endPath"):
            contours.append(cur); cur = []

    def cbounds(c):
        bp = BoundsPen(gs); r = RecordingPen(); r.value = c; r.replay(bp); return bp.bounds
    tittle = max(contours, key=lambda c: cbounds(c)[1])
    # Align tittle with dotless i (same advance in Geist, but centre to be safe).
    bi = BoundsPen(gs); gs[i_name].draw(bi)
    bd = BoundsPen(gs); gs[di_name].draw(bd)
    dx = ((bd.bounds[0] + bd.bounds[2]) - (bi.bounds[0] + bi.bounds[2])) / 2

    letters, dots = [], []
    x = 0
    for ch in text:
        gname = cmap[ord(ch)]
        pen = SVGPathPen(gs)
        gs[gname].draw(TransformPen(pen, (1, 0, 0, -1, x, 0)))
        letters.append(pen.getCommands())
        if ch == "ı":
            # Round gold tittle, centred where Geist's square one sits, so it
            # echoes the dot in the mark.
            tx0, ty0, tx1, ty1 = cbounds(tittle)
            cx, cy = (tx0 + tx1) / 2 + x + dx, -(ty0 + ty1) / 2
            rr = max(tx1 - tx0, ty1 - ty0) / 2 * 1.1
            dots.append(f"M{cx - rr:.1f} {cy:.1f}a{rr:.1f} {rr:.1f} 0 1 0 {2*rr:.1f} 0"
                        f"a{rr:.1f} {rr:.1f} 0 1 0 {-2*rr:.1f} 0Z")
        x += hmtx[gname][0] + TRACK
    width = x - TRACK
    # ink bounds
    bp = BoundsPen(gs)
    xx = 0
    for ch in text:
        g = cmap[ord(ch)]
        gs[g].draw(TransformPen(bp, (1, 0, 0, 1, xx, 0)))
        xx += hmtx[g][0] + TRACK
    r = RecordingPen(); r.value = tittle; r.replay(TransformPen(bp, (1, 0, 0, 1, 0, 0)))
    x0, y0, x1, y1 = bp.bounds
    return " ".join(letters), " ".join(dots), (x0, -y1, x1, -y0), f["OS/2"].sCapHeight


def build():
    OUT.mkdir(exist_ok=True)
    (OUT / "png").mkdir(exist_ok=True)
    letters, dots, (bx0, by0, bx1, by1), cap = wordmark_paths()
    files = {}

    # Wordmark alone (font units, baseline at y=0, flipped already)
    pad = 0
    ww, wh = bx1 - bx0, by1 - by0

    def word(fill, dotfill, tx, ty, s):
        return (f'<g transform="translate({tx:g} {ty:g}) scale({s:g})">'
                f'<path d="{letters}" fill="{fill}"/><path d="{dots}" fill="{dotfill}"/></g>')

    for name, fg, dt in [("wordmark-dark", PAPER, GOLD), ("wordmark-light", INK, GOLD_DEEP),
                         ("wordmark-mono-black", "#000", "#000"), ("wordmark-mono-white", "#FFF", "#FFF")]:
        s = 0.1
        files[f"{name}.svg"] = svg(ww * s, wh * s, word(fg, dt, -bx0 * s, -by0 * s, s))

    # Horizontal lockup. Mark diameter (ring outer = 69 units) ~ 1.5x cap height,
    # ring centre on the cap-height midline. Gap = 0.42 mark width.
    capH = cap
    ring_outer = 69.0
    m_s = (capH * 1.45) / ring_outer          # mark scale in font units
    mark_w = 100 * m_s
    gap = ring_outer * m_s * 0.30
    # mark's visible ink spans x 15.5..~76 (ring left edge to cap end); trim the box
    ink_left = (50 - 29 - 5.5) * m_s
    ink_top = (50 - 29 - 5.5) * m_s
    mark_x = -ink_left
    word_x = mark_x + (50 + 29 + 5.5) * m_s + gap - 0  # after ring right edge
    word_x -= bx0
    mid = -capH / 2                           # cap-height midline (y down)
    mark_y = mid - 50 * m_s
    top = min(mark_y + ink_top, by0)
    bottom = max(mark_y + (100 - 15.5) * m_s, by1)
    total_w = word_x + bx1
    S = 0.1
    H = (bottom - top) * S

    def lockup(ring, dotc, fg, dt, bg=None, padding=0):
        p = padding
        body = ""
        if bg:
            body += f'<rect width="{total_w*S+2*p:g}" height="{H+2*p:g}" fill="{bg}"/>'
        body += f'<g transform="translate({p:g} {p - top*S:g}) scale({S})">'
        body += mark_group(ring, dotc, mark_x, mark_y, m_s)
        body += f'<g transform="translate({word_x:g} 0)"><path d="{letters}" fill="{fg}"/><path d="{dots}" fill="{dt}"/></g>'
        body += "</g>"
        return svg(total_w * S + 2 * p, H + 2 * p, body)

    files["logo-dark.svg"] = lockup(PAPER, GOLD, PAPER, GOLD)          # for dark backgrounds
    files["logo-light.svg"] = lockup(INK, GOLD_DEEP, INK, GOLD_DEEP)   # for light backgrounds
    files["logo-mono-black.svg"] = lockup("#000", "#000", "#000", "#000")
    files["logo-mono-white.svg"] = lockup("#FFF", "#FFF", "#FFF", "#FFF")

    # Stacked lockup: mark above wordmark, centred.
    def stacked(ring, dotc, fg, dt):
        ms = ww * 0.36 / 69          # ring outer = 36% of wordmark width
        mw = 100 * ms
        gapv = 69 * ms * 0.30
        w = ww
        mx = (w - mw) / 2
        my = -(50 - 29 - 5.5) * ms
        ring_bottom = my + (50 + 29 + 5.5) * ms
        wy = ring_bottom + gapv - by0
        h = wy + by1
        body = (f'<g transform="scale({S})">' + mark_group(ring, dotc, mx, my, ms) +
                f'<g transform="translate({-bx0:g} {wy:g})"><path d="{letters}" fill="{fg}"/>'
                f'<path d="{dots}" fill="{dt}"/></g></g>')
        return svg(w * S, h * S, body)

    files["logo-stacked-dark.svg"] = stacked(PAPER, GOLD, PAPER, GOLD)
    files["logo-stacked-light.svg"] = stacked(INK, GOLD_DEEP, INK, GOLD_DEEP)

    # Mark alone, trimmed to ink (15.5..84.5 square-ish box)
    def mark_only(ring, dotc):
        return svg(69, 69, mark_group(ring, dotc, -15.5, -15.5, 1))
    files["mark-dark.svg"] = mark_only(PAPER, GOLD)
    files["mark-light.svg"] = mark_only(INK, GOLD_DEEP)
    files["mark-mono-black.svg"] = mark_only("#000", "#000")
    files["mark-mono-white.svg"] = mark_only("#FFF", "#FFF")
    files["mark-gold.svg"] = mark_only(GOLD, GOLD)

    # App tiles
    files["icon-tile.svg"] = tile(512, 0.225, 0.72)            # rounded, general use
    files["icon-maskable.svg"] = tile(512, 0, 0.58)            # full bleed, mark in 80% safe zone
    files["icon-apple.svg"] = tile(180, 0, 0.70)               # iOS rounds it
    files["icon-gold.svg"] = tile(512, 0.225, 0.72, bg=GOLD, ring=INK, dot=INK)
    # Favicon: heavier ring and dot, tighter padding, so it holds at 16px.
    files["favicon.svg"] = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" role="img" aria-label="Curiosity">'
        '<style>.r{stroke:#F3F6FA}.b{fill:#070B12}</style>'
        f'<rect class="b" width="32" height="32" rx="7"/>'
        f'<g transform="translate(.8 .8) scale(.304)"><path class="r" d="{RING}" fill="none" stroke-width="13" stroke-linecap="round"/>'
        f'<circle cx="{DOT[0]}" cy="{DOT[1]}" r="11.5" fill="{GOLD}"/></g></svg>\n')
    # Safari pinned tab / mask icon: single colour, no background
    files["mask-icon.svg"] = svg(100, 100, mark_group("#000", "#000"))

    for n, s in files.items():
        (OUT / n).write_text(s)

    # ------------------------------------------------------------ rasters
    rasters = [  # (svg, png name, width, height, transparent?)
        ("favicon.svg", "favicon-16.png", 16, 16),
        ("favicon.svg", "favicon-32.png", 32, 32),
        ("favicon.svg", "favicon-48.png", 48, 48),
        ("icon-apple.svg", "apple-touch-icon.png", 180, 180),
        ("icon-tile.svg", "icon-192.png", 192, 192),
        ("icon-tile.svg", "icon-512.png", 512, 512),
        ("icon-maskable.svg", "icon-maskable-512.png", 512, 512),
        ("icon-gold.svg", "icon-gold-512.png", 512, 512),
        ("icon-tile.svg", "icon-1024.png", 1024, 1024),
        ("mark-dark.svg", "mark-dark-1024.png", 1024, 1024),
        ("mark-light.svg", "mark-light-1024.png", 1024, 1024),
        ("logo-dark.svg", "logo-dark-2000.png", 2000, None),
        ("logo-light.svg", "logo-light-2000.png", 2000, None),
        ("logo-stacked-dark.svg", "logo-stacked-dark-1200.png", 1200, None),
        ("logo-stacked-light.svg", "logo-stacked-light-1200.png", 1200, None),
    ]
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for src, dst, w, h in rasters:
            txt = (OUT / src).read_text()
            vb = [float(v) for v in txt.split('viewBox="')[1].split('"')[0].split()]
            if h is None:
                h = round(w * vb[3] / vb[2])
            html = td / "r.html"
            html.write_text(
                "<!doctype html><style>html,body{margin:0;background:transparent}"
                f"svg{{display:block;width:{w}px;height:{h}px}}</style>{txt}")
            png = td / "r.png"
            subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                            "--force-device-scale-factor=1", "--default-background-color=00000000",
                            f"--window-size={w},{h}", f"--screenshot={png}", html.as_uri()],
                           check=True, capture_output=True)
            Image.open(png).convert("RGBA").crop((0, 0, w, h)).save(OUT / "png" / dst, optimize=True)

    # favicon.ico (16/32/48)
    ico = Image.open(OUT / "png" / "favicon-48.png")
    ico.save(OUT / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)],
             append_images=[Image.open(OUT / "png" / f"favicon-{n}.png") for n in (16, 32)])

    manifest = {
        "name": "Curiosity Limited", "short_name": "Curiosity",
        "icons": [
            {"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
        "theme_color": INK, "background_color": INK, "display": "browser", "start_url": "/",
    }
    (OUT / "site.webmanifest").write_text(json.dumps(manifest, indent=2) + "\n")
    # Site-root copies used by index.html
    SITE_ICONS = {"favicon.svg": "favicon.svg", "favicon.ico": "favicon.ico",
                  "site.webmanifest": "site.webmanifest", "png/apple-touch-icon.png": "apple-touch-icon.png",
                  "png/icon-192.png": "icon-192.png", "png/icon-512.png": "icon-512.png",
                  "png/icon-maskable-512.png": "icon-maskable-512.png"}
    for src, dst in SITE_ICONS.items():
        shutil.copyfile(OUT / src, ROOT / dst)
    print("wrote", len(files), "svgs,", len(rasters), "pngs, favicon.ico, site.webmanifest to", OUT)


if __name__ == "__main__":
    build()
