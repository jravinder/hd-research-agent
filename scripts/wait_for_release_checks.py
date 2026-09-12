#!/usr/bin/env python3
"""Fail-closed gate for a dispatched Tests run and Vercel at an exact PR SHA.

Uses stable GitHub REST endpoints via gh, not branch-protection settings or
approval-gated pull_request runs created by GITHUB_TOKEN.
"""

import argparse
import json
import subprocess
import time


def gh_json(endpoint):
    try:
        return json.loads(subprocess.check_output(
            ["gh", "api", endpoint], text=True, timeout=30,
        ))
    except (subprocess.SubprocessError, OSError, ValueError) as exc:
        raise RuntimeError(f"Checks unavailable from GitHub: {exc}") from exc


def wait_for_checks(repo, head, validation_id, retries=60, retry_delay=10):
    prefix = f"repos/{repo}"
    reason = "dispatched Tests run unavailable"
    for attempt in range(retries):
        runs = gh_json(
            f"{prefix}/actions/workflows/tests.yml/runs?event=workflow_dispatch&head_sha={head}&per_page=100"
        )["workflow_runs"]
        matching = [run for run in runs if run.get("head_sha") == head
                    and run.get("event") == "workflow_dispatch"
                    and run.get("display_title") == f"Tests {validation_id}"]
        run = max(matching, key=lambda item: item["id"]) if matching else None
        if run and run["status"] == "completed":
            if run["conclusion"] != "success":
                raise RuntimeError(f"Dispatched Tests failed: {run['conclusion']}")
            jobs = gh_json(f"{prefix}/actions/runs/{run['id']}/jobs?filter=latest&per_page=100")["jobs"]
            test_jobs = [job for job in jobs if job.get("name") == "test"]
            if not test_jobs or any(job.get("head_sha") != head or job.get("status") != "completed"
                                    or job.get("conclusion") != "success" for job in test_jobs):
                raise RuntimeError("Exact-head test job missing or not successful")
            status = gh_json(f"{prefix}/commits/{head}/status")
            if status.get("sha") != head:
                raise RuntimeError("Deployment status belongs to a different head")
            statuses = status.get("statuses", [])
            if status.get("total_count", 0) > len(statuses):
                raise RuntimeError("Incomplete deployment statuses; refusing to merge")
            if any(item.get("state") in {"failure", "error"} for item in statuses):
                raise RuntimeError("Deployment/commit status failed")
            if (any(item.get("context") == "Vercel" for item in statuses)
                    and all(item.get("state") == "success" for item in statuses)):
                print(f"Tests and Vercel succeeded for {head} (run {run['id']}).")
                return
            reason = "Vercel deployment status unavailable or pending"
        elif run:
            reason = f"dispatched Tests run is {run['status']}"
        if attempt + 1 < retries:
            print(f"Waiting for {head}: {reason}", flush=True)
            time.sleep(retry_delay)
    raise RuntimeError(f"Timed out: {reason}; refusing to merge {head}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--validation-id", required=True)
    parser.add_argument("--retries", type=int, default=60)
    parser.add_argument("--retry-delay", type=float, default=10)
    args = parser.parse_args()
    try:
        wait_for_checks(args.repo, args.head, args.validation_id, args.retries, args.retry_delay)
    except (RuntimeError, KeyError, TypeError) as exc:
        parser.exit(1, f"Release validation failed: {exc}\n")


if __name__ == "__main__":
    main()
