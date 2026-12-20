#!/bin/bash
# מפרסם את האתר: בודק את נתוני ההדמיה, מראה מה השתנה, מבקש אישור, ואז commit ו-push.
#   ./tools/publish.sh ["תיאור השינוי"]
set -euo pipefail
cd "$(dirname "$0")/.."

[ "$(git branch --show-current)" = main ] || { echo "לא על הענף main. לא פורסם."; exit 1; }
node tools/check_model.mjs || { echo "לא פורסם. מתקנים את docs/design.md ומריצים שוב."; exit 1; }

git fetch -q origin main
git merge-base --is-ancestor origin/main HEAD || { echo "יש ב-GitHub שינויים שלא נמצאים כאן. מריצים git pull ואז שוב. לא פורסם."; exit 1; }

changes=$(git status --short)
ahead=$(git rev-list --count origin/main..HEAD)
[ -n "$changes" ] || [ "$ahead" -gt 0 ] || { echo "אין שינויים לפרסם."; exit 0; }

echo; echo "יפורסם לאתר ולמאגר הציבוריים:"
[ -z "$changes" ] || { echo "$changes"; git diff HEAD --stat | tail -1; }
[ "$ahead" -eq 0 ] || git log --format='commit שעוד לא פורסם: %s' origin/main..HEAD
read -r -p "לפרסם? [y/N] " ok
[[ "$ok" =~ ^[yY]$ ]] || { echo "בוטל. שום דבר לא השתנה."; exit 0; }

if [ -n "$changes" ]; then git add -A; git commit -q -m "${1:-עדכון מסמכים}"; fi
git push -q origin main
echo "נשלח. האתר מתעדכן בדרך כלל תוך דקה או שתיים: https://operel.github.io/trailer-box/"
