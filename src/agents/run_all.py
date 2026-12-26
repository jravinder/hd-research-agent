"""Autonomous Research Pipeline — the full loop.

Scout → Analyze → Refine → Track → Compile → Build → Deploy

Every step powered by Gemma locally. The site reflects the latest
state of HD research without anyone touching it.

Usage:
  python run_all.py              # Full pipeline
  python run_all.py --scout      # Paper scout only
  python run_all.py --analyze    # Paper analyzer only
  python run_all.py --refine     # Hypothesis refiner only
  python run_all.py --track      # Target tracker only
  python run_all.py --digest     # Digest writer only
  python run_all.py --compile    # Wiki compiler only
  python run_all.py --no-publish # Run everything but don't push

Designed to run from cron/launchd. Ollama must be available.
"""

import argparse
import json
import subprocess
import sys
import uuid
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from data_store import append_json_log

if __package__:
    from .paper_analyzer import successful_analysis_pmids
else:
    from paper_analyzer import successful_analysis_pmids

ROOT = Path(__file__).parent.parent.parent
DATA_DIR = ROOT / "data"
AGENTS_DIR = Path(__file__).parent
RUN_LOG = DATA_DIR / "pipeline_log.json"
PUBLISH_PATHS = (
    "data/corpus.json", "data/analysis_log.json", "data/target_rankings.json",
    "data/hypotheses_tracker.json", "data/data.json", "data/pipeline_log.json",
    "wiki/targets.md", "wiki/hypotheses.md", "wiki/methods.md", "index.html",
)


def require_clean_publish_start():
    """Keep edits from before this run out of its public pipeline PR."""
    status = subprocess.run(
        ["git", "status", "--porcelain", "--untracked-files=all", "--", *PUBLISH_PATHS],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )
    if status.stdout.strip():
        raise RuntimeError("Refusing to publish with existing research changes")


def run_agent(name, script, timeout=600):
    """Run a single agent and return success/failure."""
    print(f"\n{'='*50}")
    print(f"  Running: {name}")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*50}\n")

    try:
        result = subprocess.run(
            [sys.executable, str(script)],
            cwd=str(ROOT),
            capture_output=False,
            timeout=timeout,
        )
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print(f"  {name} timed out after {timeout}s")
        return False
    except Exception as e:
        print(f"  {name} failed: {e}")
        return False


def check_new_papers():
    """Check if paper scout found new papers that need analysis."""
    analysis_log = DATA_DIR / "analysis_log.json"
    corpus_file = DATA_DIR / "corpus.json"

    if not corpus_file.exists():
        return 0

    with open(corpus_file) as f:
        corpus = json.load(f)

    analyzed = set()
    if analysis_log.exists():
        with open(analysis_log) as f:
            log = json.load(f)
        analyzed = successful_analysis_pmids(log)

    all_pmids = set(corpus.get("papers", {}).keys())
    return len(all_pmids - analyzed)


def successful_analysis_count():
    """Count successfully analyzed papers in the current analysis log."""
    path = DATA_DIR / "analysis_log.json"
    if not path.exists():
        return 0
    with open(path) as handle:
        return len(successful_analysis_pmids(json.load(handle)))


def refresh_data():
    """Pull fresh data from PubMed, ClinicalTrials.gov, etc."""
    print("\n  Refreshing live data...")
    result = subprocess.run(
        [sys.executable, str(ROOT / "src" / "data_fetcher.py")],
        cwd=str(ROOT),
        capture_output=False,
        timeout=120,
    )
    return result.returncode == 0


def build_site():
    """Regenerate site HTML from data."""
    build_script = ROOT / "src" / "build_site.py"
    if not build_script.exists():
        print("  build_site.py not found, skipping site build")
        return True
    print("\n  Rebuilding site...")
    result = subprocess.run(
        [sys.executable, str(build_script), "--no-deploy"],
        cwd=str(ROOT),
        capture_output=False,
        timeout=120,
    )
    return result.returncode == 0


def publish():
    """Create a PR with all changes."""
    import os
    os.chdir(ROOT)

    # Check if there are changes
    result = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True, check=True)
    if not result.stdout.strip():
        print("\n  No changes to publish.")
        return

    # A pre-staged file would be included in the commit even if it is not one
    # of the pipeline outputs listed below.
    index = subprocess.run(["git", "diff", "--cached", "--quiet"])
    if index.returncode != 0:
        raise RuntimeError("Refusing to publish with staged changes or an unreadable index")

    # A PR opened from another branch also carries that branch's commits.
    # Pipeline output must be reviewed on its own branch from the current base.
    current_branch = subprocess.run(
        ["git", "branch", "--show-current"], capture_output=True, text=True, check=True
    ).stdout.strip()
    if current_branch != "main":
        raise RuntimeError("Refusing to publish unless checked out on main")
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    base = subprocess.run(
        ["git", "rev-parse", "origin/main"], capture_output=True, text=True, check=True
    ).stdout.strip()
    if head != base:
        raise RuntimeError("Refusing to publish unless main matches origin/main")

    now = datetime.now().strftime("%Y-%m-%d-%H%M")
    branch = f"auto/pipeline-{now}-{uuid.uuid4().hex[:8]}"

    # A unique branch leaves existing work intact even on repeated runs.
    subprocess.run(["git", "checkout", "-b", branch], check=True)
    subprocess.run(["git", "add", *PUBLISH_PATHS], check=True)

    result = subprocess.run(["git", "diff", "--cached", "--quiet"])
    if result.returncode == 0:
        print("\n  No staged changes to publish.")
        subprocess.run(["git", "checkout", "main"], check=False)
        return

    # Read pipeline log for commit message (log is a list, grab last entry)
    summary = "Autonomous pipeline run"
    if RUN_LOG.exists():
        with open(RUN_LOG) as f:
            log = json.load(f)
        last_run = log[-1] if isinstance(log, list) and log else log
        if isinstance(last_run, dict):
            new_papers = last_run.get("new_papers_found", 0)
            analyzed = last_run.get("papers_analyzed", 0)
            targets = last_run.get("targets_tracked", 0)
            summary = f"Pipeline: +{new_papers} papers, {analyzed} analyzed, {targets} targets updated"

    subprocess.run(["git", "commit", "-m", summary], check=True)
    subprocess.run(["git", "push", "-u", "origin", branch], check=True)

    # Create PR
    subprocess.run([
        "gh", "pr", "create",
        "--title", f"Autonomous pipeline run {now}",
        "--body", f"Auto-generated by the research pipeline.\n\n{summary}",
        "--base", "main",
    ], check=True)

    subprocess.run(["git", "checkout", "main"], check=False)
    print(f"\n  Review PR opened: {summary}")


def save_run_log(results, new_papers, analyzed, targets_tracked):
    """Save pipeline run metadata."""
    log = {
        "timestamp": datetime.now().isoformat(),
        "results": {k: "ok" if v else "failed" for k, v in results.items()},
        "new_papers_found": new_papers,
        "papers_analyzed": analyzed,
        "targets_tracked": targets_tracked,
    }

    # Keep last 30 runs without replacing unreadable history with a new log.
    append_json_log(RUN_LOG, log, limit=30)


def main():
    parser = argparse.ArgumentParser(description="HD Research Autonomous Pipeline")
    parser.add_argument("--scout", action="store_true", help="Paper scout only")
    parser.add_argument("--analyze", action="store_true", help="Paper analyzer only")
    parser.add_argument("--refine", action="store_true", help="Hypothesis refiner only")
    parser.add_argument("--track", action="store_true", help="Target tracker only")
    parser.add_argument("--social", action="store_true", help="Social watcher only")
    parser.add_argument("--digest", action="store_true", help="Digest writer only")
    parser.add_argument("--compile", action="store_true", help="Wiki compiler only")
    parser.add_argument("--no-publish", action="store_true", help="Don't create PR")
    args = parser.parse_args()

    single_agent = any([args.scout, args.analyze, args.refine, args.track,
                        args.social, args.digest, args.compile])

    if not single_agent and not args.no_publish:
        require_clean_publish_start()

    print(f"\n{'#'*60}")
    print(f"  HD Research Autonomous Pipeline")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    if single_agent:
        print(f"  Mode: single agent")
    else:
        print(f"  Mode: full pipeline")
    print(f"{'#'*60}\n")

    results = {}
    analyzed_before = successful_analysis_count()

    # === PHASE 1: DISCOVER ===
    if not single_agent or args.scout:
        results["Paper Scout"] = run_agent("Paper Scout", AGENTS_DIR / "paper_scout.py")

    # === PHASE 2: ANALYZE ===
    if not single_agent or args.analyze:
        new_papers = check_new_papers()
        if new_papers > 0 or args.analyze:
            print(f"\n  {new_papers} unanalyzed papers found. Running analyzer...")
            results["Paper Analyzer"] = run_agent(
                "Paper Analyzer", AGENTS_DIR / "paper_analyzer.py",
                timeout=1800,  # 30 min for Gemma analysis
            )
        else:
            print(f"\n  No new papers to analyze.")
            results["Paper Analyzer"] = True

    # === PHASE 3: REFINE ===
    if not single_agent or args.refine:
        results["Hypothesis Refiner"] = run_agent(
            "Hypothesis Refiner", AGENTS_DIR / "hypothesis_refiner.py"
        )

    # === PHASE 4: TRACK ===
    if not single_agent or args.track:
        results["Target Tracker"] = run_agent(
            "Target Tracker", AGENTS_DIR / "target_tracker.py"
        )

    # === PHASE 5: SOCIAL ===
    if not single_agent or args.social:
        results["Social Watcher"] = run_agent(
            "Social Watcher", AGENTS_DIR / "social_watcher.py"
        )

    # === PHASE 6: COMPILE ===
    if not single_agent or args.compile:
        results["Wiki Compiler"] = run_agent(
            "Wiki Compiler", AGENTS_DIR / "wiki_compiler.py"
        )

    # === PHASE 7: DIGEST ===
    if not single_agent or args.digest:
        results["Digest Writer"] = run_agent(
            "Digest Writer", AGENTS_DIR / "digest_writer.py"
        )

    # === PHASE 8: BUILD ===
    if not single_agent:
        data_ok = refresh_data()
        results["Data Refresh"] = data_ok
        if data_ok:
            results["Site Build"] = build_site()

    # === SUMMARY ===
    new_papers = check_new_papers()
    analyzed_count = successful_analysis_count()

    rankings_file = DATA_DIR / "target_rankings.json"
    targets_count = 0
    if rankings_file.exists():
        with open(rankings_file) as f:
            targets_count = len(json.load(f).get("targets", []))

    print(f"\n{'#'*60}")
    print(f"  Pipeline Summary — {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"{'#'*60}")
    for name, ok in results.items():
        status = "OK" if ok else "FAILED"
        print(f"    {name:25s} {status}")
    print(f"\n    Papers in corpus:       {analyzed_count + new_papers}")
    print(f"    Papers analyzed:        {analyzed_count}")
    print(f"    Awaiting analysis:      {new_papers}")
    print(f"    Targets tracked:        {targets_count}")
    print(f"{'#'*60}\n")

    # Save run log
    save_run_log(results, new_papers, max(0, analyzed_count - analyzed_before), targets_count)

    # === PHASE 9: PUBLISH ===
    if not single_agent and not args.no_publish and all(results.values()):
        publish()
    return 1 if any(not ok for ok in results.values()) else 0


if __name__ == "__main__":
    raise SystemExit(main())
