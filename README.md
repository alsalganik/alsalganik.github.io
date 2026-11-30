# salganik.me

Static academic website for Alexander Salganik.

## Rebuild the site

Run:

```bash
python3 scripts/build_site.py
```

This regenerates the HTML pages, `assets/profile-data.js`, and `sitemap.xml` from `scripts/site_data.py`.

## Rebuild the downloadable CV

The November 2026 LaTeX source is `cv/Alexander_Salganik_CV.tex`.
With a TeX installation available, build twice to resolve page references:

```bash
mkdir -p /tmp/salganik-cv-build
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=/tmp/salganik-cv-build cv/Alexander_Salganik_CV.tex
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=/tmp/salganik-cv-build cv/Alexander_Salganik_CV.tex
cp /tmp/salganik-cv-build/Alexander_Salganik_CV.pdf cv/Alexander_Salganik_CV.pdf
```
