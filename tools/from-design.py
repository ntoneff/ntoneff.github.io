#!/usr/bin/env python3
"""Convert the Claude Design source (`AI Portfolio Site.dc.html`) into the plain
static `index.html` that GitHub Pages serves.

The design file is a `.dc.html`: it leans on Claude Design's React runtime
(`support.js`) for `<helmet>`, `<sc-if>`, `{{ }}` bindings and `style-hover`.
None of that survives outside the design tool, so this script lowers it to
ordinary HTML/CSS plus ~20 lines of vanilla JS for the lightbox.

    python3 tools/from-design.py path/to/'AI Portfolio Site.dc.html'

Re-importing after editing in Claude Design: pull the .dc.html down with the
DesignSync MCP and re-run this. Images are NOT re-importable that way, since
DesignSync truncates any file over 192 KiB; regenerate those from originals
with tools/optimize-assets.py instead.
"""
import re
import sys
import pathlib

SRC = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "AI Portfolio Site.dc.html")
OUT = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "index.html")

src = SRC.read_text()

# --- pull the two halves out of the .dc wrapper --------------------------------
helmet = re.search(r"<helmet>(.*?)</helmet>", src, re.S).group(1)
body = re.search(r"<x-dc>(.*?)</x-dc>", src, re.S).group(1)
body = body.replace(re.search(r"<helmet>.*?</helmet>", src, re.S).group(0), "")

# The bundler thumbnail template becomes the favicon instead.
thumb = re.search(
    r'<template id="__bundler_thumbnail">\s*(<svg.*?</svg>)\s*</template>', helmet, re.S
)
favicon_svg = thumb.group(1)
helmet = helmet.replace(thumb.group(0), "")

# --- <sc-if> --------------------------------------------------------------------
# showNav / showRepos are design-tool toggles that both default to true, so the
# guarded markup is simply always rendered here.
for flag in ("showNav", "showRepos"):
    body = re.sub(
        r'<sc-if value="\{\{ %s \}\}"[^>]*>(.*?)</sc-if>' % flag, r"\1", body, flags=re.S
    )

# The lightbox was a conditional subtree driven by component state. Replace it
# with static markup that starts hidden and is driven by the script below.
LIGHTBOX = """<div id="lightbox" hidden aria-modal="true" role="dialog" aria-label="Enlarged screenshot" style="position:fixed;inset:0;z-index:100;background:rgba(29,45,61,.94);flex-direction:column;align-items:center;justify-content:center;gap:20px;padding:clamp(20px,4vw,60px);cursor:zoom-out">
    <img id="lightbox-img" alt="" style="max-width:100%;max-height:78vh;object-fit:contain;border:1px solid #416180">
    <p id="lightbox-cap" style="margin:0;font-family:'IBM Plex Mono',monospace;font-size:14px;line-height:1.5;color:#94bce3;text-align:center;max-width:900px;text-wrap:pretty"></p>
    <button type="button" id="lightbox-close" class="hv-close" style="all:unset;cursor:pointer;font-family:'IBM Plex Mono',monospace;font-size:13px;letter-spacing:.1em;color:#94bce3;border:1px solid #416180;padding:10px 20px">CLOSE (ESC)</button>
  </div>"""
body = re.sub(
    r'<sc-if value="\{\{ lightboxOpen \}\}".*?</sc-if>', LIGHTBOX, body, flags=re.S
)

# --- style-hover -> real CSS ----------------------------------------------------
hover_rules, hover_seen = [], {}


def lift_hover(m):
    decls = m.group(1)
    cls = hover_seen.get(decls)
    if cls is None:
        cls = "hv%d" % (len(hover_seen) + 1)
        hover_seen[decls] = cls
        hover_rules.append(".%s:hover { %s }" % (cls, decls.rstrip(";") + ";"))
    return 'class="%s"' % cls


body = re.sub(r'style-hover="([^"]*)"', lift_hover, body)

# --- header call-to-action ------------------------------------------------------
# The design put two buttons here, both pointing at deck.html -- a slide-stage
# component that only runs inside the Claude Design runtime. The site ships one
# button pointing at the built PDF instead, using the filled style since it is
# now the only CTA.
PDF_HREF = "nico-toneff-ai-portfolio.pdf"
cta = re.search(
    r'<div style="display:flex;flex-wrap:wrap;gap:16px;align-items:center">.*?</div>',
    body,
    re.S,
)
body = body.replace(
    cta.group(0),
    '<div style="display:flex;flex-wrap:wrap;gap:16px;align-items:center">\n'
    f'      <a href="{PDF_HREF}" target="_blank" rel="noopener" '
    "style=\"font-family:'IBM Plex Mono',monospace;font-size:14px;letter-spacing:.1em;"
    'color:#1d2d3d;background:#5980a6;padding:14px 26px;border:1px solid #5980a6" '
    'class="hv1">SAVE IT AS PDF</a>\n    </div>',
)

# --- handlers, assets, loading --------------------------------------------------
# Clicks are delegated off [data-src] now, so the binding attribute can go.
body = body.replace(' onClick="{{ open }}"', "")
# Every screenshot was re-encoded to progressive JPEG by tools/optimize-assets.py.
body = re.sub(r'(src="assets/[^"]+)\.png"', r'\1.jpg"', body)
body = re.sub(r'(data-src="assets/[^"]+)\.png"', r'\1.jpg"', body)
body = body.replace("<img src=", '<img loading="lazy" decoding="async" src=')

SCRIPT = """<script>
(function () {
  var box = document.getElementById('lightbox'),
      img = document.getElementById('lightbox-img'),
      cap = document.getElementById('lightbox-cap'),
      last = null;

  function open(btn) {
    var inner = btn.querySelector('img');
    last = btn;
    img.src = (inner && (inner.currentSrc || inner.src)) || btn.dataset.src;
    img.alt = btn.dataset.cap || '';
    cap.textContent = btn.dataset.cap || '';
    box.hidden = false;
    box.style.display = 'flex';
    document.body.style.overflow = 'hidden';
    document.getElementById('lightbox-close').focus();
  }

  function close() {
    box.hidden = true;
    box.style.display = '';
    img.removeAttribute('src');
    document.body.style.overflow = '';
    if (last) { last.focus(); last = null; }
  }

  document.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-src]');
    if (btn) { open(btn); return; }
    if (!box.hidden) close();
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !box.hidden) close();
  });
})();
</script>"""

# Emit only the rules whose class survived the transforms above.
hover_rules.append(".hv-close:hover { color:#ffffff;border-color:#94bce3; }")
hover_rules = [r for r in hover_rules if ('class="%s"' % r.split(":hover")[0][1:]) in body]

favicon = (
    'data:image/svg+xml,'
    + re.sub(r"\s+", " ", favicon_svg).replace("#", "%23").replace('"', "'").strip()
)

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="{favicon}">
{helmet.strip()}
<style>
{chr(10).join(hover_rules)}
</style>
</head>
<body>
{body.strip()}
{SCRIPT}
</body>
</html>
"""

OUT.write_text(page)
print(f"wrote {OUT} ({len(page):,} bytes, {len(hover_rules)} hover rules)")
