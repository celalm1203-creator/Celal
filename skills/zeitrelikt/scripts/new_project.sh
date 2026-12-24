#!/bin/bash
# new_project.sh <folder> : empty project with the layout every script expects
set -e; D=$1; mkdir -p "$D"/{text,voice,media,cache,out}; cd "$D"
[ -f project.json ] || cat > project.json <<'J'
{"title": "Die Pyramiden", "subtitle": "Aufstieg und Geheimnis", "lang": "de", "ui": "tr", "parts": []}
J
[ -f .gitignore ] || printf 'cache/\nmedia/\nvoice/\nout/*.mp4\n' > .gitignore
ls -a
