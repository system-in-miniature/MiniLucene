# MiniLucene 可复现基准

这些是教学实现的方法论基准，不与 Apache Lucene 或生产系统比较绝对值。主要结论
是同一环境、同一语料和同一协议下的相对对照；绝对数字只作为本机运行记录。

完整证据运行：

```bash
./bench/run_all.sh --output-date 2026-08-04
```

非证据 Smoke 使用 `./bench/run_all.sh --quick --output-date smoke`。结果写入
`bench/results/<date>/results.json` 和 `report.md`。解释结果前请先阅读
[中文协议](PROTOCOL.zh-CN.md)。

> [English edition](README.md)
