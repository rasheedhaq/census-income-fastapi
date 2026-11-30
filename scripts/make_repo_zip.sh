#!/usr/bin/env bash
# Build the complete-repository submission ZIP (includes .git) from a fresh
# clone (GitHub or Azure Repos), following the Udacity ZIP instructions.
#
# Usage: scripts/make_repo_zip.sh <clone-url-or-path> [parent-dir]
#   clone URL: https://github.com/<user>/<repo>.git
#   (never put a token or PAT in the URL)
set -euo pipefail

SRC="${1:?usage: $0 <clone-url-or-path> [parent-dir]}"
PARENT="${2:-$(cd "$(dirname "$0")/../.." && pwd)}"
NAME=fastapi-ml-model-submission

case "$SRC" in
  *://*:*@*|*://*@*) echo "ERROR: credentials in clone URL" >&2; exit 1 ;;
esac

cd "$PARENT"
if [ -e "$NAME" ] || [ -e "$NAME.zip" ]; then
  echo "ERROR: $PARENT/$NAME or $NAME.zip already exists; remove it first" >&2
  exit 1
fi

git clone "$SRC" "$NAME"
cd "$NAME"
git fetch --all --tags

test -z "$(git status --porcelain)" || { echo "ERROR: tree not clean" >&2; exit 1; }
git fsck --full

missing=0
for f in README.md .github/workflows/ci.yml render.yaml .python-version main.py live_post.py request.py \
         requirements.txt model_card.md slice_output.txt \
         model/model.pkl model/encoder.pkl model/lb.pkl data/census.csv \
         tests/test_api.py tests/test_model.py \
         screenshots/continuous_integration.png \
         screenshots/continuous_deployment.png \
         screenshots/live_get.png screenshots/live_post.png \
         screenshots/example.png; do
  [ -f "$f" ] || { echo "MISSING: $f" >&2; missing=1; }
done
[ "$missing" -eq 0 ] || { echo "ERROR: required files missing" >&2; exit 1; }

if grep -nEi '://[^/@[:space:]]+@|password|token|extraheader' .git/config; then
  echo "ERROR: possible credential in .git/config" >&2; exit 1
fi

cd ..
zip -qr "$NAME.zip" "$NAME" -x "*/.venv/*" "*/__pycache__/*" "*/.pytest_cache/*" "*/.DS_Store"
unzip -tq "$NAME.zip"
unzip -l "$NAME.zip" | grep "/.git/HEAD"
ls -l "$NAME.zip"
sha256sum "$NAME.zip"
