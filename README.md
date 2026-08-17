# ntoneff.github.io

Nico Toneff's AI portfolio site — <https://ntoneff.github.io>

A single static page showing four tools built with Claude: a Jira flow timelapse,
a self-hosted personal operations dashboard, a Magic collection manager, and a
strategy RPG. No build step, no dependencies, no JavaScript framework.

## Layout

| Path | What it is |
| --- | --- |
| `index.html` | The whole site. Generated — edit the design source, not this. |
| `assets/*.jpg` | Screenshots, capped at 1800px wide, progressive JPEG q88. |
| `nico-toneff-ai-portfolio.pdf` | The PDF the header button links to. |
| `design/AI Portfolio Site.dc.html` | Source of truth for page content and layout. |
| `tools/from-design.py` | Lowers the design source into `index.html`. |
| `tools/optimize-assets.py` | Re-encodes full-res screenshots into `assets/`. |
| `.nojekyll` | Stops GitHub Pages running the files through Jekyll. |

## Editing the page

Content and layout live in Claude Design, not in `index.html`. To change the page:

1. Edit the project in Claude Design.
2. Pull `AI Portfolio Site.dc.html` down over the DesignSync MCP into `design/`.
3. Regenerate:

```bash
python3 tools/from-design.py "design/AI Portfolio Site.dc.html" index.html
```

The design file is a `.dc.html`, which leans on Claude Design's React runtime for
`<helmet>`, `<sc-if>`, `{{ }}` bindings and `style-hover`. None of that works
outside the design tool, so `from-design.py` lowers it to ordinary HTML/CSS plus
about twenty lines of vanilla JS for the screenshot lightbox. It also drops the
two header buttons that pointed at `deck.html` (a slide-stage component that only
runs inside the design runtime) and replaces them with the single PDF link.

For a one-off tweak, editing `index.html` directly is fine — just fold the same
change back into the design project, or the next regeneration will drop it.

## Editing the screenshots

Images cannot be round-tripped through Claude Design: the DesignSync MCP
truncates any file over 192 KiB, which silently corrupts 10 of the 18. The
committed JPEGs in `assets/` are the source of truth.

To re-encode from full-resolution originals, put them in `_originals/`
(gitignored) and run:

```bash
python3 tools/optimize-assets.py _originals assets
```

## Local preview

```bash
python3 -m http.server 4173
```

## Known gaps

- The deck (`deck.html` in the Claude Design project) is not ported. It needs a
  standalone rewrite of the slide-stage component before it can be hosted here.
- The PDF is built from `case-studies/` in the private `portfolio` repo and
  covers career-automation where this site covers the Jira flow timelapse. The
  two are companions, not mirrors.
- The repo labels in sections 02–04 (`vi-dashboard`, `mtgdb`, `game-one`) link to
  the GitHub profile; those repos are currently private.
