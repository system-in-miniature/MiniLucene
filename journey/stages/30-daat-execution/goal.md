# Stage 30 · Document-at-a-time execution / Document-at-a-time 执行

<!-- journey: chapter=11 tests_added=5 -->

## English

### Goal

Build document-at-a-time execution and explain its boundary from an executable counterexample, runtime state, and the critical statement.

### Deliverable files

- `pyproject.toml`
- `src/minilucene/search/__init__.py`
- `src/minilucene/search/collector.py`
- `src/minilucene/search/iterators.py`
- `src/minilucene/search/reader.py`
- `src/minilucene/search/scorer.py`
- `src/minilucene/search/searcher.py`
- `tests/contract/test_collect_then_fetch.py`
- `tests/unit/search/test_corpus_stats.py`
- `tests/unit/search/test_daat_scorer.py`
- `tests/unit/search/test_iterators.py`
- `tests/unit/search/test_topk.py`
- `uv.lock`

### The problem at this point

DAAT changes cost and control flow, but a merged segment also exposed two hidden hot paths: eager segment-sized fallback allocation and repeated linear posting scans.

### Test contract

#### See the failure first

Differential tests preserve DAAT hit and score equality, while corpus-statistics regressions exercise missing norms and posting lookup on merged segment shapes.

<!-- journey-file: tests/contract/test_collect_then_fetch.py -->
<!-- journey-file: tests/unit/search/test_corpus_stats.py -->
<!-- journey-file: tests/unit/search/test_daat_scorer.py -->
<!-- journey-file: tests/unit/search/test_iterators.py -->
<!-- journey-file: tests/unit/search/test_topk.py -->
#### Document-at-a-time execution test evidence

##### What this test locks

These tests lock the Stage's happy path, boundary conditions, visible failures, and recovery invariants.

##### How it constructs the counterexample

Differential tests preserve DAAT hit and score equality, while corpus-statistics regressions exercise missing norms and posting lookup on merged segment shapes.

##### Key test statement

```python
assert results.total_hits == 10
```

This assertion binds the observable result to the Stage's state, visibility, or durability boundary rather than merely checking that a call returned.

##### What a failure means

A failure means the implementation crossed the semantic, ordering, ownership, or recovery boundary just introduced.

### Basic concepts

Iterator/scorer trees stream candidates into bounded Top-K; reader statistics use lazy fallback only when norms are absent and binary search locates a document inside postings.

### Why this mechanism is necessary

DAAT changes cost and control flow, but a merged segment also exposed two hidden hot paths: eager segment-sized fallback allocation and repeated linear posting scans. Without an explicit boundary, every later mechanism would depend on accidental behavior.

### Runtime mental model

The planner builds streaming scorers, the collector fetches only winners, and the reader avoids work proportional to an entire segment for each score lookup.

### Mechanism blocks

<!-- journey-file: src/minilucene/search/collector.py -->
<!-- journey-file: src/minilucene/search/iterators.py -->
<!-- journey-file: src/minilucene/search/reader.py -->
<!-- journey-file: src/minilucene/search/scorer.py -->
<!-- journey-file: src/minilucene/search/searcher.py -->
#### Document-at-a-time execution mechanism

##### What it is and why it appears

Iterator/scorer trees stream candidates into bounded Top-K; reader statistics use lazy fallback only when norms are absent and binary search locates a document inside postings.

##### Runtime role

The planner builds streaming scorers, the collector fetches only winners, and the reader avoids work proportional to an entire segment for each score lookup.

##### Statement understanding

Oracle equality protects semantics; lazy fallback and binary search remove the profiled merge regression without changing hit counts.

<!-- journey-file: pyproject.toml -->
<!-- journey-file: src/minilucene/search/__init__.py -->
<!-- journey-file: uv.lock -->
#### Package, fixture, and project support

These files only keep exports, test corpora, dependencies, and the runtime environment reproducible; they are supporting wiring rather than Lucene mechanism logic.

### Verification evidence

Run `uv run pytest -q $(cat journey/stages/30-daat-execution/tests.txt)`, then use Journey Check to compare the cumulative source with the canonical Stage.

### Durable takeaways

Oracle equality protects semantics; lazy fallback and binary search remove the profiled merge regression without changing hit counts.

### Explain it in your own words

Explain the failure window this Stage closes, how runtime state changes, and which statement protects the boundary.

### Textbook

[Chapter 11](https://github.com/system-in-miniature/mini-lucene/blob/main/docs/tutorial/11-daat.md)

## 中文

### 目标

实现Document-at-a-time 执行，并能从可执行反例、运行时状态与关键语句解释其边界。

### 交付文件

- `pyproject.toml`
- `src/minilucene/search/__init__.py`
- `src/minilucene/search/collector.py`
- `src/minilucene/search/iterators.py`
- `src/minilucene/search/reader.py`
- `src/minilucene/search/scorer.py`
- `src/minilucene/search/searcher.py`
- `tests/contract/test_collect_then_fetch.py`
- `tests/unit/search/test_corpus_stats.py`
- `tests/unit/search/test_daat_scorer.py`
- `tests/unit/search/test_iterators.py`
- `tests/unit/search/test_topk.py`
- `uv.lock`

### 当前遇到的问题

DAAT 会改变成本与控制流，但 Segment Merge 还暴露了两条隐藏 Hot Path：Eager Segment-sized Fallback 分配与重复的线性 Posting Scan。

### 测试契约

#### 先看会坏在哪里

差分测试保持 DAAT Hit 与 Score 相等，Corpus-statistics 回归则在 Merge 后的 Segment 形状上覆盖 Missing Norm 与 Posting Lookup。

<!-- journey-file: tests/contract/test_collect_then_fetch.py -->
<!-- journey-file: tests/unit/search/test_corpus_stats.py -->
<!-- journey-file: tests/unit/search/test_daat_scorer.py -->
<!-- journey-file: tests/unit/search/test_iterators.py -->
<!-- journey-file: tests/unit/search/test_topk.py -->
#### Document-at-a-time 执行测试证据

##### 测试锁定什么

这些测试锁定本 Stage 的正常路径、边界条件、失败可见性与恢复不变量。

##### 如何构造反例

差分测试保持 DAAT Hit 与 Score 相等，Corpus-statistics 回归则在 Merge 后的 Segment 形状上覆盖 Missing Norm 与 Posting Lookup。

##### 关键测试语句

```python
assert results.total_hits == 10
```

这条断言把可观察结果与本 Stage 的状态、可见性或持久性边界绑定，而不只检查调用返回。

##### 失败意味着什么

失败说明实现跨越了刚建立的语义、顺序、所有权或恢复边界。

### 基本概念

Iterator/Scorer Tree 把 Candidate 流式送入有界 Top-K；Reader Statistics 仅在 Norm 缺失时惰性构造 Fallback，并用二分查找在 Posting 中定位 Document。

### 为什么需要这个机制

DAAT 会改变成本与控制流，但 Segment Merge 还暴露了两条隐藏 Hot Path：Eager Segment-sized Fallback 分配与重复的线性 Posting Scan。 若不建立明确边界，后续机制只能依赖偶然行为。

### 运行时心智模型

Planner 构建 Streaming Scorer，Collector 只 Fetch Winner，Reader 避免每次 Score Lookup 都执行与整个 Segment 成比例的工作。

### 机制板块

<!-- journey-file: src/minilucene/search/collector.py -->
<!-- journey-file: src/minilucene/search/iterators.py -->
<!-- journey-file: src/minilucene/search/reader.py -->
<!-- journey-file: src/minilucene/search/scorer.py -->
<!-- journey-file: src/minilucene/search/searcher.py -->
#### Document-at-a-time 执行机制

##### 是什么，为什么现在需要

Iterator/Scorer Tree 把 Candidate 流式送入有界 Top-K；Reader Statistics 仅在 Norm 缺失时惰性构造 Fallback，并用二分查找在 Posting 中定位 Document。

##### 在运行时做什么

Planner 构建 Streaming Scorer，Collector 只 Fetch Winner，Reader 避免每次 Score Lookup 都执行与整个 Segment 成比例的工作。

##### 关键语句理解

Oracle 相等保护语义；Lazy Fallback 与二分查找在不改变 Hit Count 的前提下消除 Profile 定位到的 Merge Regression。

<!-- journey-file: pyproject.toml -->
<!-- journey-file: src/minilucene/search/__init__.py -->
<!-- journey-file: uv.lock -->
#### 包、Fixture 与工程支撑

这些文件只保持包导出、测试语料、依赖与运行环境可复现，不把支撑接线误讲成 Lucene 机制。

### 验证证据

运行 `uv run pytest -q $(cat journey/stages/30-daat-execution/tests.txt)`，再用 Journey Check 比较累计源码与标准 Stage。

### 需要真正记住的内容

Oracle 相等保护语义；Lazy Fallback 与二分查找在不改变 Hit Count 的前提下消除 Profile 定位到的 Merge Regression。

### 用自己的话讲清楚

请解释这个 Stage 关闭的失败窗口、运行时状态如何变化，以及哪条语句守住边界。

### 教材

[第 11 章](https://github.com/system-in-miniature/mini-lucene/blob/main/docs/zh/tutorial/11-daat.md)
