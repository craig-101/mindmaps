# Mindmaps for the FRCA

One-page visual summaries of BJA Education articles, arranged by the RCoA syllabus.

- `site/` is the published static website (landing page, master index, giant mindmap view, PDFs, per-section ZIPs)
- `mindmaps_json/` holds the mindmap content; `render2.js` renders it to `mindmaps_pdf/`
- `site_sections.json` maps each article (PMC id) to a syllabus section and subsection
- `build_site.py` rebuilds `site/` from the above: `python3 build_site.py`

The site is deployed as a Render static site from `site/` (see `render.yaml`); pushing to `main` redeploys it.

An independent revision resource, not affiliated with or endorsed by the Royal College of Anaesthetists or BJA Education.
