#!/bin/zsh
# Open the next N PMC PDF links from bjaed_pdf_links.md in your default browser,
# a few seconds apart. Usage: ./open_next.sh [N=10] [GAP_SECONDS=4]
N=${1:-10}
GAP=${2:-4}
cd "$(dirname "$0")"
grep -o '(https://pmc[^)]*)' bjaed_pdf_links.md | tr -d '()' | head -n "$N" | while read -r url; do
  echo "Opening $url"
  open "$url"
  sleep "$GAP"
done
