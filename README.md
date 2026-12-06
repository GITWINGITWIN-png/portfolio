# Portfolio

Personal portfolio site of Kawinphop Junjuae: one static page (HTML and CSS, no JavaScript, no build step),
hosted on Cloudflare.

## Layout

```
site/            everything that is served
  index.html     the page
  style.css      styles, light and dark mode (the six-line design plan is at the top)
  art/           spectrogram.png and one drawing per project, made by scripts/make_art.py
  fonts/         Red Hat Display and Red Hat Text (SIL Open Font License), self-hosted
  favicon.svg
  _headers       HTTP headers Cloudflare Pages adds (security policy, CV caching)
  cv/            CV PDF, built by scripts/build_cv.sh
scripts/
  build_cv.sh    builds the web CV from the job-search CV source, without the phone number
  make_art.py    draws site/art/ (numpy only; fixed seeds, so reruns give the same files)
```

The page uses no JavaScript and loads nothing from other sites, so `_headers` can set a strict
Content-Security-Policy. Fonts are served from `site/fonts/` for the same reason.

## Preview locally

```bash
python3 -m http.server -d site 8000   # then open http://localhost:8000
```

## Deploy

Deployed on Cloudflare (Workers, static assets) from this GitHub repo: every push to `main` deploys.
Live: https://portfolio-kawinphop.kawinphop-jun.workers.dev/

## Update the CV

```bash
scripts/build_cv.sh   # rebuilds site/cv/Kawinphop-Junjuae-CV.pdf, then commit and push
```
