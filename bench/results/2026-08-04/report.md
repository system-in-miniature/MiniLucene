# MiniLucene benchmark report

> Methodology benchmark for an educational implementation. Absolute values are
> not production-system comparisons. Same-machine, same-protocol relative
> comparisons are the primary result; absolute values are recorded for this run.

## Environment

- Kernel: `6.18.33.2-microsoft-standard-WSL2`; WSL2: `True`; Python: `3.12.2 | packaged by conda-forge | (main, Feb 16 2024, 20:50:58) [GCC 12.3.0]`
- Memory: `{'MemTotal': '16374428 kB', 'MemAvailable': '12754676 kB'}`; logical CPUs: `20`
- Power disclaimer: unknown; CPU governor, host load, thermal state, and AC/battery state were not controlled
- Full `lscpu` output and environment snapshot are embedded in `results.json`.

## Index build throughput

| Documents | Median docs/s | Spread (max-min) | Min | Max |
|---:|---:|---:|---:|---:|
| 10,000 | 3844.4 | 100.8 | 3779.2 | 3880.0 |
| 50,000 | 1814.9 | 91.6 | 1754.8 | 1846.4 |

## Query latency

| Query | p50 ms | p95 ms | p99 ms | Hits |
|---|---:|---:|---:|---:|
| term | 1158.874 | 1173.737 | 1173.737 | 34,190 |
| boolean_and | 1210.009 | 1288.740 | 1288.740 | 17,681 |
| boolean_or | 2324.178 | 2385.965 | 2385.965 | 49,416 |
| phrase | 5756.492 | 5937.038 | 5937.038 | 4,546 |

## Segment merge comparison

| Query | Segments | Before median ms | After median ms | Speedup |
|---|---:|---:|---:|---:|
| term | 5 -> 1 | 336.859 | 1173.749 | 0.29x |
| boolean_and | 5 -> 1 | 363.217 | 1228.498 | 0.30x |
| boolean_or | 5 -> 1 | 691.166 | 2305.161 | 0.30x |
| phrase | 5 -> 1 | 1264.856 | 5779.894 | 0.22x |

## Method and limits

Each point uses one warmup round and five formal rounds. Query percentiles use all recorded per-call samples and nearest-rank p50/p95/p99. Index throughput reports the median and full min-to-max spread across five independent builds. Setup is excluded from query timing. Fixed synthetic seed: `20260804`.

This single-machine Python teaching kernel is sensitive to host scheduling, filesystem cache, WSL2 virtualization, and uncontrolled power/thermal state. It does not establish production capacity or parity with Apache Lucene.
