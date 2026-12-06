#!/usr/bin/env bash
# Build the CV PDF that the website offers for download.
#
# Why: the CV source lives in the job-search project (profile/cv-swe-data.md) and includes a phone number,
# which should not sit on a public website (bots harvest numbers from public pages). Instead of keeping a
# second copy of the CV, this script removes the phone number from a temporary copy and prints it with the
# same converter the job-search project uses, so the web CV always matches the latest source.
#
# Run from anywhere:  scripts/build_cv.sh
set -euo pipefail

JOB=~/Projects/job-search/internship-2570
SRC="$JOB/profile/cv-swe-data.md"
CONVERTER="$JOB/scripts/cv_pdf.py"
PYTHON=~/Projects/scrape-bakeoff/.venv-crawl4ai/bin/python   # has Playwright + Chromium installed
OUT="$(cd "$(dirname "$0")/.." && pwd)/site/cv/Kawinphop-Junjuae-CV.pdf"

# Thai mobile numbers look like 0XX-XXX-XXXX; allow spaces or no separators too.
PHONE='0[0-9]{1,2}[- ]?[0-9]{3}[- ]?[0-9]{4}'

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

# Drop the " | <phone>" part of the contact line and keep everything else.
sed -E "s/ *\| *${PHONE}//" "$SRC" > "$tmp/cv-web.md"

if grep -Eq "$PHONE" "$tmp/cv-web.md"; then
  echo "A phone number is still in the web CV source; not building." >&2
  exit 1
fi

"$PYTHON" -I "$CONVERTER" "$tmp/cv-web.md" "$OUT"

# Check the PDF text too, in case the converter adds anything.
if command -v pdftotext >/dev/null && pdftotext "$OUT" - | grep -Eq "$PHONE"; then
  echo "A phone number is in the built PDF; deleting it." >&2
  rm -f "$OUT"
  exit 1
fi

echo "Built $OUT"
