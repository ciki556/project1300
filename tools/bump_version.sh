#!/bin/sh
# Give the stylesheet and app script a new address so browsers (and GitHub Pages' cache) load the latest copy.
cd "$(dirname "$0")/.." && V=$(date +%Y%m%d%H%M) && \
sed -i.bak "s#href=\"css/style.css[^\"]*\"#href=\"css/style.css?v=$V\"#; s#src=\"js/app.js[^\"]*\"#src=\"js/app.js?v=$V\"#" index.html && rm -f index.html.bak && echo "version $V"
