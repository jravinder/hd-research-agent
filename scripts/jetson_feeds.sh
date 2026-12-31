#!/usr/bin/env bash
# Pull and aggregate the hub's feeds on the Jetson.
#
# These jobs are network and parsing only. No model is loaded and none is
# needed, which is why they belong here rather than on the Mac: the Mac keeps
# the model work, the Jetson keeps the fetching and aggregating.
#
# Install it on the Jetson with cron, for example every four hours:
#   0 */4 * * * /home/<user>/hd-research-agent/scripts/jetson_feeds.sh
#
# It lands its work through a branch and a pull request. It never pushes to
# main and it never rescores a published drug idea.

set -uo pipefail

REPO="${HD_REPO:-$HOME/hd-research-agent}"
PYTHON="${HD_PYTHON:-python3}"
LOG_DIR="${HD_LOG_DIR:-$HOME/logs/hd-research-agent}"
BRANCH="auto/jetson-feeds-$(date +%Y%m%d-%H%M%S)"

mkdir -p "$LOG_DIR"
LOG="$LOG_DIR/feeds-$(date +%Y%m%d-%H%M%S).log"
exec > >(tee -a "$LOG") 2>&1

echo "=== Jetson feed run $(date -Is) ==="
cd "$REPO" || { echo "No repo at $REPO"; exit 1; }

# No model is used here. Say so loudly so a later change does not quietly
# start one on a machine we decided would not run them.
export HD_LLM_BACKEND=none
export HD_SKIP_RESCORE=1

failed=0
step() {  # step <name> <hard|soft> <command...>
  local name="$1" mode="$2"; shift 2
  echo "--- $name"
  if "$@"; then return 0; fi
  echo "    $name failed"
  [ "$mode" = hard ] && failed=1
  return 0
}

git fetch origin main --quiet && git checkout -q -B "$BRANCH" origin/main || {
  echo "Could not start a clean branch from origin/main"; exit 1; }

step "bluesky feed"    soft "$PYTHON" src/social_fetcher.py --limit 25
step "public data"     hard "$PYTHON" src/data_fetcher.py
step "trial countries" soft "$PYTHON" src/trial_geography.py
step "drug chemistry"  soft "$PYTHON" src/chem_fetcher.py
step "target evidence" soft "$PYTHON" src/target_evidence.py
step "safety signals"  soft "$PYTHON" src/safety_signals.py
step "claim sources"   soft "$PYTHON" scripts/refresh_claims.py
step "claims page"     hard "$PYTHON" scripts/build_claims.py
step "programmes page" hard "$PYTHON" scripts/build_programmes.py
step "hub map"         hard "$PYTHON" scripts/build_map.py
step "drug ideas page" hard "$PYTHON" scripts/build_hypotheses.py

# Checks decide whether anything is committed at all.
step "site link check" hard "$PYTHON" scripts/check_site_links.py --local .
step "programmes test" hard "$PYTHON" tests/test_programmes_page.py
step "social test"     hard "$PYTHON" tests/test_social_feed.py
step "geography test"  hard "$PYTHON" tests/test_trial_geography.py
step "hub map test"    hard "$PYTHON" tests/test_map_page.py
step "chemistry test"  hard "$PYTHON" -m pytest -q tests/test_drug_chemistry.py
step "target test"     hard "$PYTHON" -m pytest -q tests/test_target_evidence.py
step "safety test"     hard "$PYTHON" -m pytest -q tests/test_safety_signals.py

if [ "$failed" -ne 0 ]; then
  echo "A required step failed. Nothing committed."
  exit 1
fi

if git diff --quiet && git diff --cached --quiet; then
  echo "Nothing changed. Done."
  exit 0
fi

git add -A data/ claims.html programmes.html hypotheses.html map.html
git -c user.name="HD Research Jetson" \
    -c user.email="noreply@hdresearch.xyz" \
    commit -q -m "Feeds refresh from the Jetson: $(date +%Y-%m-%d\ %H:%M)"
git push -q -u origin "$BRANCH" || { echo "Push failed"; exit 1; }

if command -v gh >/dev/null 2>&1; then
  gh pr create --base main --head "$BRANCH" \
    --title "Feeds refresh from the Jetson, $(date +%Y-%m-%d)" \
    --body "Automated feed pull and aggregation on the Jetson. No model ran. Data and generated pages only." \
    || echo "Branch pushed. Open the pull request by hand."
else
  echo "Branch pushed: $BRANCH"
fi
echo "=== done $(date -Is) ==="
