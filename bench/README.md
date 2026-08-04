# Reproducible benchmarks

教学实现的方法论基准，不与生产系统对比绝对值。核心产出是相同环境、相同数据和相同协议下的相对对比；绝对数字只作运行记录。

Run the full evidence benchmark from the repository root:

```bash
./bench/run_all.sh --output-date 2026-08-04
```

For a non-evidence smoke check:

```bash
./bench/run_all.sh --quick --output-date smoke
```

Results are written to `bench/results/<date>/results.json` and `report.md`. See [PROTOCOL.md](PROTOCOL.md) before interpreting them.
