# Cache test (offline, deterministic: no API calls, no real savings measured)

Key = SHA-256 of model, prompt version, system prompt, settings, question, ordered retrieved context (IDs + text), access scope. Base key: `9563e77a90917d62…`

| Change | Observed | Expected | Result |
|---|---|---|---|
| Same inputs again | HIT (reuse) | HIT | PASS |
| Source text changed, same source ID (contract amended) | MISS (new call) | MISS | PASS |
| Retrieved chunks in a different order | MISS (new call) | MISS | PASS |
| Different model | MISS (new call) | MISS | PASS |
| Prompt version bumped | MISS (new call) | MISS | PASS |
| Temperature changed | MISS (new call) | MISS | PASS |
| Different access scope (other team/user) | MISS (new call) | MISS | PASS |
| Question re-phrased (same meaning) | MISS (new call) | MISS | PASS |

**100-request simulation** (20 distinct questions × 5): 20 misses, 80 hits, hit rate 80%. This is an upper bound for a workload with that repetition, not a measured saving.

## Discussion
- **Stale data:** because the source *text* is in the key, an amended contract produces a miss even if its ID is unchanged. Caching on IDs only would serve the old answer.
- **TTL:** still set an expiry (e.g. 24 h) so model-side changes and policy updates are picked up.
- **Confidentiality:** the access scope is in the key, so one user/team never receives another's cached answer. Cached answers contain contract data: store encrypted, do not log prompts with real contracts.
- **Semantic caching** (re-phrased questions) would raise the hit rate but can return a wrong answer for a subtly different question; not used here.
- **Evaluation runs must be uncached** so latency/cost reflect real calls.

All invalidation checks: **PASS**
