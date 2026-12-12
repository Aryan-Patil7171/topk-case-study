#!/bin/sh
# Markdown -> standalone HTML (pandoc) -> PDF (wkhtmltopdf)
cd "$(dirname "$0")"
for f in design_document final_report viva_prep; do
  [ -f "$f.md" ] || continue
  pandoc "$f.md" -s --css style.css --metadata pagetitle="$f" -o "$f.html"
  wkhtmltopdf -q --enable-local-file-access --disable-smart-shrinking --zoom 1.32 -s A4 -T 16 -B 16 -L 16 -R 16 \
    "$f.html" "$f.pdf"
done
