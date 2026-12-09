"""PA4 cache test: shows WHEN a cached LLM answer may be reused and when it must be invalidated.

    python -m src.pa4_cache_test        -> writes outputs/cache_test.md

Offline and deterministic: no API call, so it demonstrates cache-key logic, NOT real savings.
Key = SHA-256 over model, prompt version, system prompt, generation settings, question,
ordered retrieved context (IDs AND text) and access scope.
"""
import hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def cache_key(model, prompt_version, system, question, context, settings, scope):
    payload = {'model': model, 'prompt_version': prompt_version, 'system': system, 'question': question,
               'context': [[c['id'], c['text']] for c in context], 'settings': settings, 'scope': scope}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def main():
    sections = {json.loads(l)['source_id']: json.loads(l)['text'] for l in (ROOT / 'data/sections_25.jsonl').read_text().splitlines() if l.strip()}
    ctx = [{'id': i, 'text': sections[i]} for i in ('CTR-001::FEES', 'CTR-001::TERM', 'CTR-001::SECURITY')]
    base = dict(model='gemini-2.5-flash', prompt_version='pa3-v1', system='Answer only from evidence.',
                question='What is Aurora Cloud Systems annual fixed fee?', context=ctx, settings={'temperature': 0}, scope='team01')
    k0 = cache_key(**base)
    edited = [dict(c) for c in ctx]; edited[0]['text'] = edited[0]['text'].replace('120,000', '125,000')
    cases = [
        ('Same inputs again', dict(base), True),
        ('Source text changed, same source ID (contract amended)', dict(base, context=edited), False),
        ('Retrieved chunks in a different order', dict(base, context=list(reversed(ctx))), False),
        ('Different model', dict(base, model='gemini-2.5-flash-lite'), False),
        ('Prompt version bumped', dict(base, prompt_version='pa3-v2'), False),
        ('Temperature changed', dict(base, settings={'temperature': 0.7}), False),
        ('Different access scope (other team/user)', dict(base, scope='team02'), False),
        ('Question re-phrased (same meaning)', dict(base, question='Aurora Cloud Systems: annual fixed fee?'), False),
    ]
    rows, ok = [], True
    for name, kw, expect_same in cases:
        same = cache_key(**kw) == k0
        ok &= same == expect_same
        rows.append(f"| {name} | {'HIT (reuse)' if same else 'MISS (new call)'} | {'HIT' if expect_same else 'MISS'} | {'PASS' if same == expect_same else 'FAIL'} |")
    # 100-request simulation: 20 distinct golden questions, each asked 5 times
    cache, hits = {}, 0
    qs = [l.split(',', 2)[1] for l in (ROOT / 'data/golden_25.csv').read_text().splitlines()[1:21]]
    for i in range(100):
        k = cache_key(**dict(base, question=qs[i % 20]))
        hits += k in cache
        cache.setdefault(k, 'response')
    md = ['# Cache test (offline, deterministic: no API calls, no real savings measured)\n',
          f'Key = SHA-256 of model, prompt version, system prompt, settings, question, ordered retrieved context (IDs + text), access scope. Base key: `{k0[:16]}…`\n',
          '| Change | Observed | Expected | Result |', '|---|---|---|---|', *rows, '',
          f'**100-request simulation** (20 distinct questions × 5): {100 - hits} misses, {hits} hits, hit rate {hits}%. '
          'This is an upper bound for a workload with that repetition, not a measured saving.\n',
          '## Discussion',
          '- **Stale data:** because the source *text* is in the key, an amended contract produces a miss even if its ID is unchanged. Caching on IDs only would serve the old answer.',
          '- **TTL:** still set an expiry (e.g. 24 h) so model-side changes and policy updates are picked up.',
          '- **Confidentiality:** the access scope is in the key, so one user/team never receives another\'s cached answer. Cached answers contain contract data: store encrypted, do not log prompts with real contracts.',
          '- **Semantic caching** (re-phrased questions) would raise the hit rate but can return a wrong answer for a subtly different question; not used here.',
          '- **Evaluation runs must be uncached** so latency/cost reflect real calls.',
          f'\nAll invalidation checks: **{"PASS" if ok else "FAIL"}**']
    out = ROOT / 'outputs'; out.mkdir(exist_ok=True)
    (out / 'cache_test.md').write_text('\n'.join(md) + '\n')
    print('\n'.join(md))
    return ok


if __name__ == '__main__':
    raise SystemExit(0 if main() else 1)
