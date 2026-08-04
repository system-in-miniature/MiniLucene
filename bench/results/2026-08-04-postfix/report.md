# MiniLucene segment merge postfix benchmark

> Merge-only rerun of the 2026-08-04 evidence protocol. Absolute values are single-machine observations; the primary result is the same-run five-segment versus one-segment comparison.

## Method

- Deterministic 50,000-document corpus, seed `20260804`.
- Same term, Boolean AND, Boolean OR, and exact phrase queries with `top_k=10` before and after merging five immutable segments into one.
- One warmup plus five formal calls per query/segment state; setup and merge time excluded.
- Full environment and raw samples are in `results.json`; Git base is `c3f4a1be59dd`, with the postfix working tree intentionally uncommitted (`pending-commit`).

## Fix-before versus postfix evidence

`Merge speedup` is five-segment median divided by one-segment median; values above 1 mean the merged index is faster.

| Query | Fix-before 5 seg ms | Fix-before 1 seg ms | Fix-before speedup | Postfix 5 seg ms | Postfix 1 seg ms | Postfix speedup | Hits (5/1) |
|---|---:|---:|---:|---:|---:|---:|---:|
| term | 336.859 | 1173.749 | 0.29x | 119.994 | 105.404 | 1.14x | 34,190 / 34,190 |
| boolean_and | 363.217 | 1228.498 | 0.30x | 124.012 | 138.748 | 0.89x | 17,681 / 17,681 |
| boolean_or | 691.166 | 2305.161 | 0.30x | 245.446 | 228.693 | 1.07x | 49,416 / 49,416 |
| phrase | 1264.856 | 5779.894 | 0.22x | 165.313 | 152.333 | 1.09x | 4,546 / 4,546 |

## Interpretation and limits

The repeatable 3.33x-4.57x one-segment slowdown is gone. Three query shapes improve after merge; Boolean AND's postfix one-segment median is 11.9% higher, but its raw before/after ranges overlap (`119.694-170.765ms` versus `114.208-167.146ms`). With only five samples and uncontrolled WSL2 scheduling, CPU governor, power, and thermal state, this run does not resolve that smaller difference as signal or noise.

Only the requested merge experiment was rerun. Index-throughput and standalone query experiments were intentionally omitted to save time. See [diagnosis.md](diagnosis.md) for the profile-backed root cause and [results.json](results.json) for raw evidence.
