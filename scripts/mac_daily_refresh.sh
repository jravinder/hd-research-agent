#!/bin/bash
# Daily data refresh, run on Ravinder's Mac instead of GitHub Actions.
#
# It does what .github/workflows/daily-update.yml does, in the same order, with
# the local Ollama model instead of a hosted one. It only commits when every
# check passes, and it lands the result on main through a pull request, because
# this repository's rule is that nothing is pushed straight to main.
#
# Run it by hand with:  scripts/mac_daily_refresh.sh
# launchd runs it from ~/Library/LaunchAgents/xyz.hdresearch.daily-refresh.plist

set -u -o pipefail

REPO_DIR="${HD_REFRESH_DIR:-/Users/red/github/hd-research-agent/.worktrees/daily-refresh}"
PYTHON="${HD_REFRESH_PYTHON:-/Users/red/.venvs/hd-refresh/bin/python}"
LOG_DIR="${HD_REFRESH_LOG_DIR:-/Users/red/Library/Logs/hd-research-agent}"
LOG="$LOG_DIR/daily-refresh-$(date +%Y-%m-%d).log"

export HD_LLM_BACKEND="${HD_LLM_BACKEND:-ollama}"
export OLLAMA_BASE_URL="${OLLAMA_BASE_URL:-http://127.0.0.1:11434}"
export HD_AGENT_MODEL="${HD_AGENT_MODEL:-gemma4:latest}"
export PATH="/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin:$PATH"

mkdir -p "$LOG_DIR"
exec >>"$LOG" 2>&1

say() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*"; }
die() { say "STOPPED: $*"; exit 1; }

say "=== refresh start (pid $$) ==="
say "repo $REPO_DIR"
say "model $HD_AGENT_MODEL at $OLLAMA_BASE_URL"

cd "$REPO_DIR" || die "no checkout at $REPO_DIR"
command -v git >/dev/null || die "git not found"
[ -x "$PYTHON" ] || die "no python at $PYTHON"

# The network has to be up. Without it every fetch returns nothing and the run
# would look like a quiet day instead of a failure.
curl -sf -m 15 -o /dev/null https://api.github.com || die "no network"
# The fallback backend stays local: no scheduled job may depend on Google AI
# Studio or any other hosted service as its base.
case "$HD_LLM_BACKEND" in
  ollama) : ;;
  *) die "HD_LLM_BACKEND is '$HD_LLM_BACKEND'; the fallback backend for a scheduled refresh is the local model" ;;
esac

# The frontier tier is the one deliberate exception, and only when a key has
# been put there on purpose. Paper triage goes to Claude Haiku and the
# published hypothesis reasoning to Claude Opus; with no key both fall back to
# the local model and the run costs nothing, exactly as before. What the run
# actually spent is written to data/model_usage.json at the end.
if [ -f "$REPO_DIR/.env" ]; then
  set -a; . "$REPO_DIR/.env"; set +a
fi
if [ -n "${ANTHROPIC_API_KEY:-}" ]; then
  say "frontier tier on: $("$PYTHON" src/model_router.py 2>/dev/null | tr '\n' ' ')"
else
  say "no ANTHROPIC_API_KEY; every model step runs on the local model at no cost"
fi

# Every hosted call in every step appends one line here, so the end of the run
# can report what it really spent instead of an estimate.
export HD_MODEL_USAGE_LOG="$LOG_DIR/model-usage-$(date +%Y-%m-%d-%H%M%S).jsonl"

# The model runs on this Mac and nowhere else: Ravinder asked for no model work
# on the Jetson, which also answered about thirteen times slower. If Ollama is
# not up here, the data still refreshes and the model steps simply do nothing.
if ! curl -sf -m 15 -o /dev/null "$OLLAMA_BASE_URL/api/tags"; then
  say "WARNING: Ollama is not answering on this Mac; the model jobs will be skipped"
fi

# Start from main exactly as it is on GitHub. Anything left behind by an
# earlier run is thrown away, so a half-finished run never reaches a commit.
git fetch origin --quiet || die "fetch failed"
git checkout --quiet main || die "cannot check out main"
git reset --hard --quiet origin/main || die "cannot reset to origin/main"
git clean -fdq -e .venv -e scripts/mac_daily_refresh.sh || true
BASE="$(git rev-parse HEAD)"
say "main is $BASE"

step() {                       # step <name> <allowed to fail> <command...>
  local name="$1" soft="$2"; shift 2
  say "-> $name"
  if "$@"; then
    say "   ok"
  elif [ "$soft" = soft ]; then
    say "   failed, carrying on (this step is allowed to fail)"
  else
    die "$name failed"
  fi
}

# --- the pipeline, in the workflow's order -------------------------------
step "scout preprints"      soft "$PYTHON" src/agents/preprint_scout.py --days 30 --incremental
step "knowledge base"       soft "$PYTHON" src/knowledge_base.py --max-new 10
# A scheduled run refreshes data and never rescores a published drug idea:
# that pass is reviewed by a person. See HD_SKIP_RESCORE in src/build_site.py.
export HD_SKIP_RESCORE=1
step "build site"           hard "$PYTHON" src/build_site.py --no-deploy --refresh-data
step "clinical validator"   soft "$PYTHON" src/clinical_validator.py
step "convergence"          soft "$PYTHON" src/convergence_analyzer.py
step "evidence synthesizer" soft "$PYTHON" src/evidence_synthesizer.py
step "hypotheses page"      hard "$PYTHON" scripts/build_hypotheses.py
step "refresh claims"       soft "$PYTHON" scripts/refresh_claims.py
step "claims page"          hard "$PYTHON" scripts/build_claims.py
step "trial countries"      soft "$PYTHON" src/trial_geography.py
step "drug chemistry"       soft "$PYTHON" src/chem_fetcher.py
step "target evidence"      soft "$PYTHON" src/target_evidence.py
step "safety signals"       soft "$PYTHON" src/safety_signals.py
step "programmes page"      hard "$PYTHON" scripts/build_programmes.py
step "research workspace"   hard "$PYTHON" scripts/build_research_workspace.py

# --- the checks that decide whether anything is committed ----------------
step "site link check"      hard "$PYTHON" scripts/check_site_links.py --local .
step "site checks test"     hard "$PYTHON" tests/test_site_checks.py
step "hypotheses page test" hard "$PYTHON" tests/test_hypotheses_page.py
step "programmes page test" hard "$PYTHON" tests/test_programmes_page.py
step "geography test"       hard "$PYTHON" tests/test_trial_geography.py
step "chemistry test"       hard "$PYTHON" -m pytest -q tests/test_drug_chemistry.py
step "target test"          hard "$PYTHON" -m pytest -q tests/test_target_evidence.py
step "safety test"          hard "$PYTHON" -m pytest -q tests/test_safety_signals.py

step "model spend report"  soft "$PYTHON" src/model_router.py --report "$HD_MODEL_USAGE_LOG" "nightly refresh $(date '+%Y-%m-%d')"

step "vercel static output" hard "$PYTHON" scripts/prepare_vercel_static.py
step "vercel link check"    hard "$PYTHON" scripts/check_site_links.py --local public --source-root . --skip-api

# --- commit only data and generated pages -------------------------------
# Named one by one. Other research files are written by the tests and must
# never ride along.
PUBLISH="
data/data.json
data/corpus.json
data/preprints.json
data/knowledge_base.json
data/clinical_validation.json
data/convergence.json
data/evidence_brief.json
data/evidence_brief.md
data/research_workspace.json
data/pipeline_log.json
data/model_usage.json
data/claim_sources.json
data/hypotheses_tracker.json
data/falsification_report.json
data/falsification_report.md
index.html
hypotheses.html
claims.html
"
for f in $PUBLISH; do
  [ -e "$f" ] && git add -- "$f"
done

# A tracked file the pipeline changed but that is not on the list above would
# leave a page disagreeing with the data it was built from. Say so in the log.
LEFT="$(git diff --name-only)"
[ -n "$LEFT" ] && say "NOTE: changed but not committed: $(echo $LEFT | tr '\n' ' ')"

if git diff --cached --quiet; then
  say "nothing changed today, no commit"
  say "=== refresh done ==="
  exit 0
fi

BRANCH="auto/mac-refresh-$(date +%Y%m%d-%H%M%S)"
git config user.name "Ravinder Jilkapally"
git config user.email "jravinderreddy@gmail.com"
git checkout -q -b "$BRANCH" || die "cannot create $BRANCH"
git commit -q -m "Auto-update: $(date '+%Y-%m-%d') data refresh (Mac)" || die "commit failed"
HEAD_SHA="$(git rev-parse HEAD)"
say "committed $HEAD_SHA on $BRANCH"

git push -q -u origin "$BRANCH" || die "push failed"

if command -v gh >/dev/null; then
  PR="$(gh pr list --head "$BRANCH" --base main --state open --json number --jq '.[0].number // empty')"
  if [ -z "$PR" ]; then
    gh pr create --head "$BRANCH" --base main \
      --title "Daily data refresh $(date '+%Y-%m-%d')" \
      --body "Refreshed on the Mac by scripts/mac_daily_refresh.sh. Every check in that script passed before the commit was made. Log: $LOG" \
      >/dev/null || die "could not open the pull request"
    PR="$(gh pr list --head "$BRANCH" --base main --state open --json number --jq '.[0].number // empty')"
  fi
  [ -n "$PR" ] || die "no pull request number"
  say "pull request #$PR"
  gh pr merge "$PR" --merge --match-head-commit "$HEAD_SHA" || die "merge of #$PR failed, it is waiting for review"
  say "merged #$PR into main"
  gh api "repos/{owner}/{repo}/git/refs/heads/$BRANCH" -X DELETE >/dev/null 2>&1 || true
else
  say "gh is not installed; branch $BRANCH is pushed and waiting for a pull request"
fi

git checkout -q main && git reset --hard --quiet "origin/main" 2>/dev/null || true
say "=== refresh done ==="
