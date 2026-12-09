# SIMULATED FIXTURES - not LLM performance

Run date: 2026-12-09 19:19 CET · Python 3.14.7 · school package pa4_standalone, default illustrative rates (input 1.0 / output 4.0 USD per 1M tokens).

All predictions below come from the school's fixture data, not from any LLM. They test the evaluation logic only.

## fixture_runner --variant basic

```
{
  "mode": "SIMULATED FIXTURE \u2014 not actual LLM performance",
  "variant": "basic",
  "n": 25,
  "exact_match": 0.8,
  "token_f1": 0.8,
  "citation_rate": 0.0,
  "estimated_cost_usd": 0.01,
  "mean_latency_ms": 300.0
}
```

## fixture_runner --variant grounded

```
{
  "mode": "SIMULATED FIXTURE \u2014 not actual LLM performance",
  "variant": "grounded",
  "n": 25,
  "exact_match": 0.88,
  "token_f1": 0.88,
  "citation_rate": 0.88,
  "estimated_cost_usd": 0.0195,
  "mean_latency_ms": 650.0
}
```

## fixture_runner --variant guarded

```
{
  "mode": "SIMULATED FIXTURE \u2014 not actual LLM performance",
  "variant": "guarded",
  "n": 25,
  "exact_match": 1.0,
  "token_f1": 1.0,
  "citation_rate": 1.0,
  "estimated_cost_usd": 0.0265,
  "mean_latency_ms": 950.0
}
```

## cache_demo

```
{'requests': 100, 'misses': 20, 'hits': 80, 'hit_rate': 0.8}
```
