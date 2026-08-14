# Segment Merge 查询回归诊断

Merge Benchmark 是公平的修复前后对比：两侧使用相同的确定性 50,000 篇文档、已提交 Index、Query Definition、`top_k=10`、Warmup/正式轮数，并在 Five-to-one Merge 两侧各新开一个 Reader。Setup 与 Merge 工作不计入 Query Timing，四种查询的 Hit Count 全部保持一致。

在 20,000 篇文档的复现上运行 `cProfile`，发现 `ReaderView` 中两个随 Segment Size 变化的算法。第一，`field_length()` 使用 `mapping.get(field, (0,) * segment.max_doc)`：即使 Field 存在，Python 仍会为每个 Scored Hit 急切构造默认 Tuple，因此一个合并后的 20k Segment 在这里耗时 0.228s，而五个 4k Segment 合计 0.063s。第二，`has_phrase()` 会为每个 Candidate 和 Term 重新开始线性 Posting Scan；Merge 后其 Generator 耗时 0.885s，而 Merge 前为 0.172s。一个仅修改 Runtime 的假设测试避开急切默认值并改用 Binary Search，把 20k Term/AND/OR/Phrase 在 Merge 前的 54.0/50.0/91.2/45.9ms 与 Merge 后的 45.3/51.4/92.3/53.6ms 对比出来，从而在编辑 Production Code 前确认两个根因。

修复把 Field Lookup 与 Zero Fallback 分离，并在已经严格排序的 Posting Tuple 上使用 `bisect_left`。它不改变 Query Semantics、Public API 或持久化 Segment Format。两个 Regression Test 现在分别约束 Field-length Peak Allocation 不随 `max_doc` 增长，以及 Phrase Posting Access 为对数级。

50k 修复后证据运行消除了先前系统性的 3.33x-4.57x Merge Penalty：Merge 后 Term、OR 与 Phrase 快 1.07x-1.14x；AND 为 0.89x（慢 11.9%），但五样本区间重叠，而且主机/电源状态未受控。剩余 AND 差异不能归因于已确认的随 Segment Size 变化的算法回归；需要更多重复或受控 CPU 条件，才能区分噪声与较小效应。

证据边界：`results.json` 保留每个正式 50k 修复后 Benchmark Sample 和环境快照。先前的 20k cProfile 与 Runtime Monkeypatch 假设运行是诊断 Console Run；其原始 Profiler State 未持久化，因此上述计时细节是记录的观察，而不是可独立复放的产物。两个确定性 Regression Test 仍直接覆盖代码层根因。
