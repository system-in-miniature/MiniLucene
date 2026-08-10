# Reproducible benchmarks

These are methodology benchmarks for an educational implementation, not
absolute-value comparisons with production systems. Their primary output is a
relative comparison under the same environment, data, and protocol; absolute
numbers are retained only as run records.

Run the full evidence benchmark from the repository root:

```bash
./bench/run_all.sh --output-date 2026-08-04
```

For a non-evidence smoke check:

```bash
./bench/run_all.sh --quick --output-date smoke
```

Results are written to `bench/results/<date>/results.json` and `report.md`. See [PROTOCOL.md](PROTOCOL.md) before interpreting them.

> [Chinese edition](README.zh-CN.md)
