# MiniLucene 基准协议

这是 Python 教学内核的方法论基准，不与 Apache Lucene 或生产系统比较绝对值。
主要输出是同机、同语料、同协议下的相对比较。

## 环境与统计

每份 `results.json` 保存 CPU、内存、内核、WSL2、Python、逻辑核数、Git SHA
和时间戳。CPU Governor、主机负载、温度和供电未受控制。语料固定使用种子
`20260804`；每个测量点预热一次、正式运行五次，保留原始样本并报告 Median、
p50、p95、p99 或完整 Min/Max 范围。

## 实验与边界

- 索引构建使用 10k 与 50k 文档；语料生成不计时，Create、Analysis、Segment
  Publication、Commit 和 Close 计时。
- 查询对照使用同一 50k 已提交索引和 `top_k=10`，覆盖 Term、Boolean AND、
  Boolean OR 与精确 Phrase。
- Merge 对照先构建五个不可变 Segment，再合并为一个；前后运行完全相同的查询，
  并校验完整 Hit Count。
- 修复后聚焦实验只重跑 Merge 对照，以隔离 Profile 定位的 Reader Hot Path；
  原始样本、环境和根因记录位于 `bench/results/2026-08-04-postfix/`。

文件系统缓存、WSL2 调度和教学实现自身的 Phrase/DAAT 差异都会影响绝对结果；
这些数字不能证明生产容量或 Apache Lucene 性能等价。

> [English edition](PROTOCOL.md)
