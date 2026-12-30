#!/bin/sh
# Makes the PDF of the paper or the supplement with LaTeX. Needs pandoc, lualatex with the Libertinus fonts, and rsvg-convert.
# Usage: sh latex/build.sh paper|supplement output.pdf ["10.5281/zenodo.NNN"]
# paper.md and supplement.md are the only source of the text. DRAFT= (set, but empty) leaves out the word "draft".
# AUTHOR changes the byline. ROOT is the folder of the .md and .svg files (default: the folder above this one).
set -e
SRC=$1; OUT=$(realpath -m "$2"); export DOI="$3"; [ -n "$DOI" ] || unset DOI
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "${ROOT:-$HERE/..}" && pwd)
export VERSIONLINE="30 December 2026${DRAFT-, draft}"
W=$(mktemp -d); cp "$ROOT"/*.jpg "$W" 2>/dev/null || true
for f in "$ROOT"/*.svg; do rsvg-convert -f pdf -o "$W/$(basename "${f%.svg}").pdf" "$f"; done
cd "$HERE"; pandoc -f markdown-implicit_figures-smart -t latex-smart --wrap=none --lua-filter=filter.lua --template=template.tex "$ROOT/$SRC.md" -o "$W/$SRC.tex"
cd "$W"; for i in 1 2 3; do lualatex -interaction=nonstopmode -halt-on-error "$SRC.tex" > out.txt || { grep -A6 '^!' out.txt; exit 1; }; done
grep -i "Overfull .hbox\|undefined\|missing character" "$SRC.log" || true
cp "$SRC.pdf" "$OUT"; [ -z "$KEEP" ] || { mkdir -p "$KEEP"; cp "$SRC.tex" *.jpg *.pdf "$KEEP"; }; rm -rf "$W"
