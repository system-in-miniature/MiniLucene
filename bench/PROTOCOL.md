# MiniLucene benchmark protocol

This is a methodology benchmark for an educational implementation. It does not compare absolute values with production systems. The primary output is the relative comparison produced on one machine under one protocol; absolute values are recorded only for this run.

## Environment disclosure

Every `results.json` embeds the complete `lscpu` output, `/proc/meminfo` total and available memory, kernel/platform and WSL2 detection, Python version/executable, logical CPU count, Git commit, and capture timestamp. CPU governor, host load, thermal state, and AC/battery power state are uncontrolled and reported as unknown.

## Method

- Synthetic documents are deterministic with seed `20260804`.
- Every measurement point has one warmup round and five formal rounds.
- Latency points retain raw per-call samples and report median plus nearest-rank p50/p95/p99.
- Throughput points retain five raw runs and report median plus full min-to-max spread.
- Index builds use 10k and 50k documents. Synthetic documents are materialized before timing; create, analysis, segment publication, commit, and close are in the timed region.
- Query comparisons use the same 50k-document committed index, `top_k=10`, and term, Boolean AND, Boolean OR, and exact phrase queries. Setup is excluded.
- Merge comparison builds five immutable segments, measures identical query cases, manually merges five to one, and measures again.
- Each measurement point is sized below two minutes and the complete project run is budgeted below 15 minutes on the disclosed host.

## Scope and interpretation

MiniLucene is a single-machine Python teaching kernel. Filesystem cache, WSL2 virtualization, host scheduling, and the intentionally different phrase/DAAT paths affect results. Do not use these numbers as production capacity or Apache Lucene parity evidence.

> [Chinese edition](PROTOCOL.zh-CN.md)
