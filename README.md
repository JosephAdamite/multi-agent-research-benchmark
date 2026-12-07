# Multi-Agent Research Benchmark

## Research question

Are multiple collaborating AI agents more effective than a single intelligent AI agent?

## Background
Specialists can divide a research task and combine evidence, but coordination costs and information loss may offset accuracy improvements.

## Hypothesis
Collaborative agents may improve evidence integration for decomposable multi-document tasks. The benefit may disappear for simple tasks or tasks requiring tightly coupled reasoning.

## Experimental design
Paired synthetic document tasks include direct lookup, aggregation, cross-document comparison and a cross-document eligibility decision. Compare one model call, an independent same-model review plus reconciliation (three calls), and two specialist workers plus aggregation (three calls). All conditions use the same underlying model and source corpus; workers receive different source documents. The aggregator also receives the full corpus and worker reports. Each final answer includes an answer string and supporting source IDs. Calls are sequential; no parallel execution or independent model training is implied.

## Measures
Answer accuracy, exact citation-set accuracy, joint answer-and-citation accuracy, calls, input/output tokens and measured elapsed model-call time; also accuracy by task type. The three-call comparison controls call count, not tokens. Token usage is measured only with the live backend.

## Limitations
The benchmark uses synthetic templated documents, not open-ended web research. It does not yet enforce equal token budgets or estimate monetary cost. Extend with held-out real public documents, human-validated evidence, repeated trials, uncertainty intervals, concurrent workers and budget-matched comparisons.

**Status:** Expanded AI-assisted research prototype; live-model experiments pending.


## Running the experiment
Python 3.10+; standard library only.

```sh
python -m unittest -v
python experiment.py --backend mock --n 24 --out results/smoke.json
```

Mock responses are scripted fixtures for testing the evaluation harness; mock scores are **not** evidence about AI capabilities.

For a real-model experiment, set ANTHROPIC_API_KEY and ANTHROPIC_MODEL in your local environment (choose a supported model ID), then run:

```sh
python experiment.py --backend anthropic --n 24 --out results/live.json
```

This invokes a paid API. Start small, keep keys out of source control and inspect raw responses. The live API path has not been validated in this revision. Record model ID, code revision, date, sample size and cost before reporting results.

## Research integrity
AI-assisted experimental implementation. No verified live-model findings are claimed. All cases are synthetic; never use employer or customer records. Review the implementation and report failures and limitations as well as successes.
