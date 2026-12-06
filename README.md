# Portfolio

Personal portfolio site of Kawinphop Junjuae: one static page (HTML and CSS, no JavaScript, no build step),
hosted on Cloudflare Pages.

## Layout

```
site/            everything that is served
  index.html     the page
  style.css      styles, light and dark mode
  favicon.svg
  _headers       HTTP headers Cloudflare Pages adds (security policy, CV caching)
  cv/            CV PDF, built by scripts/build_cv.sh
scripts/
  build_cv.sh    builds the web CV from the job-search CV source, without the phone number
```

## Preview locally

```bash
python3 -m http.server -d site 8000   # then open http://localhost:8000
```

## Deploy

Cloudflare Pages is connected to this GitHub repo: every push to `main` deploys.
Settings: framework preset **None**, build command **empty**, build output directory **`site`**.

## Update the CV

```bash
scripts/build_cv.sh   # rebuilds site/cv/Kawinphop-Junjuae-CV.pdf, then commit and push
```
