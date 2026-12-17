#!/usr/bin/env bash
# Publica o site: gera dist/ e envia para o branch gh-pages (GitHub Pages).
# Só rodar depois da aprovação expressa da Dra. Thays.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 build.py
touch dist/.nojekyll
REV=$(git rev-parse --short HEAD)
TMP=$(mktemp -d)
cp -a dist/. "$TMP"/
cd "$TMP"
git init -q -b gh-pages
git add -A
git -c user.name="$(git -C "$OLDPWD" config user.name)" \
    -c user.email="$(git -C "$OLDPWD" config user.email)" \
    commit -qm "Publicação do site (build de $REV)"
git push -q -f https://github.com/thaysoliveirafragoso-sys/site-fragoso-williams gh-pages
rm -rf "$TMP"
echo "Publicado: build de $REV no branch gh-pages."
