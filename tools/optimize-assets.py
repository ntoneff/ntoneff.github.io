#!/usr/bin/env python3
"""Re-encode full-resolution screenshots into the web assets the site ships.

    python3 tools/optimize-assets.py _originals assets

Every screenshot is capped at 1800px wide (roughly 2x the widest slot the layout
gives an image) and written as progressive JPEG at quality 88. That takes the
set from ~7.3 MB of PNG down to ~2.7 MB with no visible loss at display size.

Output is always .jpg regardless of input extension; tools/from-design.py
rewrites the design file's .png references to match.

Note on provenance: the originals are NOT in this repo. They cannot be pulled
back out of Claude Design either -- the DesignSync MCP truncates any file over
192 KiB, which silently corrupts 10 of the 18. The committed JPEGs in assets/
are the source of truth for the site.
"""
import os
import sys
import glob
from PIL import Image

SRC = sys.argv[1] if len(sys.argv) > 1 else "_originals"
DST = sys.argv[2] if len(sys.argv) > 2 else "assets"
MAX_WIDTH = 1800
QUALITY = 88

os.makedirs(DST, exist_ok=True)
total_in = total_out = 0

for path in sorted(glob.glob(os.path.join(SRC, "*"))):
    if not path.lower().endswith((".png", ".jpg", ".jpeg")):
        continue
    stem = os.path.splitext(os.path.basename(path))[0]
    im = Image.open(path).convert("RGB")
    w, h = im.size
    if w > MAX_WIDTH:
        im = im.resize((MAX_WIDTH, round(h * MAX_WIDTH / w)), Image.LANCZOS)
    out = os.path.join(DST, stem + ".jpg")
    im.save(out, "JPEG", quality=QUALITY, optimize=True, progressive=True)

    a, b = os.path.getsize(path), os.path.getsize(out)
    total_in += a
    total_out += b
    print(f"{stem + '.jpg':26s} {w}x{h} -> {im.size[0]}x{im.size[1]}  {a:>9,} -> {b:>8,}")

if total_in:
    print(f"\nTOTAL {total_in:,} -> {total_out:,} ({total_out / total_in:.0%})")
