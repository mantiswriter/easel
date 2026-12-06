#!/usr/bin/env bash
# Deploy the demo to Vercel (team vk-0d0f, project easle-demo; live at https://easel-wa.vercel.app) from this checkout.
#   bash web/demo/deploy_vercel.sh
# Copies only what the demo reads into web/demo/.vercel-bundle/ (synthetic samples, the services database, the
# recommender, the rules engine; no benchmark, eval runs or Unite Us files), then deploys that folder to production.
# Keys and DEMO_PASSWORD live in the Vercel project's Environment Variables, never in this repo.
set -euo pipefail
ROOT="${ROOT:-$(cd "$(dirname "$0")/../.." && pwd)}"
OUT="$ROOT/web/demo/.vercel-bundle"
mkdir -p "$OUT"
find "$OUT" -mindepth 1 -maxdepth 1 ! -name .vercel -exec rm -rf {} +
mkdir -p "$OUT/api" "$OUT/web" "$OUT/data/services/out" "$OUT/data/services/places/out" "$OUT/evals/persona_experiment"
rsync -a --exclude .vercel-bundle --exclude tests --exclude __pycache__ --exclude 'essel-*' --exclude /demo/evals --exclude /demo/handouts "$ROOT/web/demo" "$OUT/web/"
cp "$ROOT"/data/services/*.py "$OUT/data/services/"
rsync -a --exclude __pycache__ "$ROOT/data/services/lib" "$OUT/data/services/"
cp "$ROOT/data/services/out/services.json" "$OUT/data/services/out/"
cp "$ROOT/data/services/places/out/place_matches.csv" "$OUT/data/services/places/out/"
rsync -a --exclude __pycache__ "$ROOT/evals/persona_experiment/v3" "$OUT/evals/persona_experiment/"
cp "$ROOT/web/demo/vercel/index.py" "$OUT/api/index.py"
printf '.env*\n' > "$OUT/.vercelignore"
cp "$ROOT/web/demo/vercel/vercel.json" "$ROOT/web/demo/vercel/requirements.txt" "$OUT/"
# The page header shows when the services data last changed; the hosted copy has no git, so stamp it here.
C=$(git -C "$ROOT" log -1 --format=%h -- data/services/out/services.json)
D=$(git -C "$ROOT" log -1 --format=%cs -- data/services/out/services.json)
H=$(git -C "$ROOT" rev-parse --short HEAD)
printf '{"commit": "%s", "date": "%s", "head": "%s"}\n' "$C" "$D" "$H" > "$OUT/web/demo/data_version.json"
cd "$OUT"
[ -d .vercel ] || npx --yes vercel@latest link --yes --project easle-demo --scope vk-0d0f
npx --yes vercel@latest deploy --prod --yes --scope vk-0d0f
