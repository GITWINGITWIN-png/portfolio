# PROGRESS: portfolio site

Goal: a public portfolio page to link from the CV, GitHub profile and applications, hosted free on Cloudflare Pages.

## Decisions (owner, 2026-12-06)

- Deploy via GitHub + Cloudflare Pages Git integration: push to `main` deploys.
- Contact on the page: email + GitHub only. No phone number (public pages get harvested); it stays in the CV PDFs sent directly.
- CV downloadable from the site, **without** the phone number and without a photo. Built by `scripts/build_cv.sh`
  from `job-search/internship-2570/profile/cv-swe-data.md` (no second CV copy to keep in sync).
- English only.
- Content rule: every claim comes from the public profile README or the CV (which traces to `profile/evidence.md`).
- Commits without the Claude co-author line, the same as the other public repos (owner, 2026-11-25).

## Milestones

- [x] 1. Static page: header, 10 projects in three groups, experience and education, skills, contact; light and dark mode; checked at 1280px and 390px
- [x] 2. Web CV build script with phone-number guard (checks the Markdown and the PDF text); PDF is one page
- [x] 3. Cloudflare `_headers`: strict CSP (page loads nothing external), nosniff, no-cache for the CV
- [x] 4. GitHub repo created and pushed (public, 2026-12-06): https://github.com/GITWINGITWIN-png/portfolio
- [x] 5. Owner connected the repo on Cloudflare as a Worker with static assets: https://portfolio-kawinphop.kawinphop-jun.workers.dev/ (2026-12-06)
- [x] 6. Live check (2026-12-06): page 200, CV 200 as PDF with no-cache, CSP/nosniff/referrer headers present, `_headers` and README not served
- [x] 6b. Redesign (owner: "too plain", 2026-12-06). Sources: Anthropic's frontend-design skill, the artifacts design guide, examples (Brittany Chiang, Colorlib student list: anav.dev, asmaa.dev).
  Idea: a signal-analysis readout. Real STFT spectrogram across the top, one drawing per project (scripts/make_art.py),
  key figure per project from the CV, nav + closing contact band, Red Hat fonts self-hosted. Checked at 1440, 1280, 720, 390 px, light and dark; no sideways scroll.
- [x] 7a. Site linked from the GitHub profile README (2026-12-07)
- [x] 7d. Polymarket card filled in from the CV (owner's part, stack, 2.8M key figure); web CV rebuilt (2026-12-07)
- [ ] 7b. Owner: put the URL in the GitHub profile "website" field (Edit profile)
- [ ] 7c. CV link: **on hold** (owner, 2026-12-07). The full workers.dev URL wraps the contact line and pushes the
  no-photo CVs to 2 pages; a "Portfolio" link text fits but was not chosen. Revisit after a short custom domain.

## Later ideas (not started)

- Custom domain instead of `*.workers.dev` (unblocks 7c)
- Screenshots or a short demo GIF per project
- Add WER/DER numbers for meeting minutes once measured (the CV holds no accuracy claim until then)
