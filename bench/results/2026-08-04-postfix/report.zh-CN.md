# MiniLucene Segment Merge 修复后基准

> 仅复跑 2026-08-04 证据协议中的 Merge。绝对值是单机观察；主要结果是同一次运行内 Five-segment 与 One-segment 的对比。

## 方法

- 确定性的 50,000 篇文档语料，Seed `20260804`。
- 在五个 Immutable Segment 合并成一个的前后，使用相同的 Term、Boolean AND、Boolean OR 和 Exact Phrase Query，且 `top_k=10`。
- 每种 Query/Segment State 执行一次 Warmup 和五次正式调用；Setup 与 Merge 时间不计入。
- 完整环境与原始样本位于 `results.json`；Git Base 为 `c3f4a1be59dd`，修复后工作树有意保持未提交（`pending-commit`）。

## 修复前与修复后证据

`Merge speedup` 是 Five-segment Median 除以 One-segment Median；大于 1 表示合并后的 Index 更快。

| 查询 | 修复前 5 seg ms | 修复前 1 seg ms | 修复前 Speedup | 修复后 5 seg ms | 修复后 1 seg ms | 修复后 Speedup | Hits（5/1） |
|---|---:|---:|---:|---:|---:|---:|---:|
| term | 336.859 | 1173.749 | 0.29x | 119.994 | 105.404 | 1.14x | 34,190 / 34,190 |
| boolean_and | 363.217 | 1228.498 | 0.30x | 124.012 | 138.748 | 0.89x | 17,681 / 17,681 |
| boolean_or | 691.166 | 2305.161 | 0.30x | 245.446 | 228.693 | 1.07x | 49,416 / 49,416 |
| phrase | 1264.856 | 5779.894 | 0.22x | 165.313 | 152.333 | 1.09x | 4,546 / 4,546 |

## 解释与限制

可重复的 3.33x-4.57x One-segment Slowdown 已消失。三种 Query Shape 在 Merge 后改善；Boolean AND 修复后的 One-segment Median 高 11.9%，但其原始前后区间重叠（`119.694-170.765ms` 对 `114.208-167.146ms`）。只有五个样本，且 WSL2 调度、CPU Governor、电源和温度状态未受控，因此本次运行无法判定这个较小差异是信号还是噪声。

只复跑了请求的 Merge 实验。为节省时间，Index-throughput 与独立 Query 实验有意省略。Profile 支撑的根因见 [diagnosis.md](diagnosis.md)，原始证据见 [results.json](results.json)。
