# Rerun the abstract-analysis experiment

This runs a new analysis of a saved paper snapshot. It does not reproduce the archived model output bit for bit, fetch current papers, validate a drug, or publish changes to the website.

## Prerequisites

Use Python 3 with the repository requirements installed and a reachable Ollama server with the selected model installed. The historical experiment used `llama3.1:8b`; this runner retains that default. An 8B model needs sufficient memory and disk space on the inference machine. Model access and an actual inference run are not verified by the offline tests.

```bash
git clone https://github.com/jravinder/hd-research-agent
cd hd-research-agent
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Start Ollama on your inference machine and install the model there, for example with `ollama pull llama3.1:8b`. Then configure the endpoint and model explicitly:

```bash
export OLLAMA_BASE_URL=http://localhost:11434
export HD_AGENT_MODEL=llama3.1:8b
python3 src/run_experiment.py --check
```

`--check` requests the model list only. It does not run inference or create output files. An unreachable server or missing model exits with an error. For a remote server, set its reachable URL; no author-specific private address is built in. Do not expose an unauthenticated model server publicly.

## Small first run

```bash
python3 src/run_experiment.py --limit 1 --output-dir /tmp/hd-experiment-1-first-run
```

The output directory must not already exist. Choose a new path for each run. Omitting `--output-dir` creates a timestamped directory under `data/runs/`, leaving the published `data/experiment_001_*` artifacts untouched.

The command writes a Markdown report and raw JSON. Analysis failures are retained in the results and produce a nonzero exit status. Model scores are uncalibrated suggestions, not probabilities of clinical benefit. Changing the model or input snapshot changes the experiment.

The analysis prompt includes only the first 800 characters of each saved abstract.
The model can omit context or invent unsupported mechanisms and drug-approval
claims; successful execution does not validate its scientific output.

## Verified example

On October 24, 2026, a one-paper run completed using the already-installed
`gemma4:latest` model, including a second run from clean committed source and a
fresh virtual environment. Both returned one analysis and five hypotheses;
the hypothesis lists differed. This is an explicit model substitution, not a
reproduction of the historical Llama output. The default Llama preflight was
also verified to reject a missing model. See the [execution receipt](evidence/reproduction-360/README.md)
for the exact source revision, dependency versions, model digest and outputs.

```bash
HD_AGENT_MODEL=gemma4:latest python3 src/run_experiment.py --check
HD_AGENT_MODEL=gemma4:latest python3 src/run_experiment.py --limit 1 --output-dir /tmp/hd-gemma-first-run
```

This example requires that model to be installed on your configured Ollama
server. It does not prove full-corpus or Kaggle GPU execution.

The committed 22-paper snapshot includes one empty abstract. That row is recorded as a failed analysis without an inference call; a full run therefore reports partial failure even if all other calls succeed. The input snapshot is preserved, not silently repaired or relabeled.

Remove `--limit 1` to analyze the full saved snapshot. Use `--input /path/to/papers.json` for a different snapshot with the same paper fields. Record the Git revision, input hash, Ollama/model version, hardware and outputs when sharing a run. A new run is not automatically part of the published registry.

## Offline verification

```bash
python3 -m unittest discover -s tests -p test_experiment_runner.py
```

The tests use fixtures and a local Ollama-compatible HTTP stub. They verify configuration, preflight, CLI wiring, failure status and output isolation without model weights or external services. They do not measure scientific accuracy or actual model performance.
