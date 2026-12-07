# Multi Agent Research Benchmark

**Status: AI-assisted starter experiment, not a completed research study.**

## Research question
When does decomposing a task among specialist agents help, compared with a single agent and equal-call review?

## Method
Compare one call, three calls with independent review, and three calls with two specialist workers and an aggregator. Each case uses generated source values with exact ground truth. Record accuracy, model calls, tokens and latency. Calls are sequential to make accounting simple.

## Reproduce locally
Python 3.10+; no third-party dependencies.

```sh
python -m unittest -v
python experiment.py --backend mock --n 20 --out results/smoke.json
```
The mock is scripted to return expected answers. It only verifies plumbing and scoring, not AI performance. Its output is explicitly labelled. Do not cite mock accuracy as an experimental finding.

## Run a real model
Set `ANTHROPIC_API_KEY` and `ANTHROPIC_MODEL` in your environment (choose a currently available model ID). This uses a paid API; start small and check costs. Never commit your API key.

```sh
python experiment.py --backend anthropic --n 20 --out results/live.json
```
Review raw outputs; record the exact model, experiment date, code revision, sample size, and limitations. The API adapter has not been live-tested in this package. No real-model results are supplied.

## Limitations and next research steps
Replace arithmetic with harder document-based QA, enforce matched token budgets, add concurrent workers and evaluate citation accuracy. The current arithmetic tasks are intentionally simple and do not establish benefits on research tasks.

## Research integrity
Review and modify the generated code yourself, retain attribution for AI assistance, and publish only results that you actually run and verify. Synthetic data only; no employer or client information.
