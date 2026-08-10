# MiniLucene 教程

> [英文版](../index.md)

MiniLucene 是一个紧凑的 Python 词法搜索参考实现，用来串联字段模式、分析器、
位置倒排索引、BM25、不可变段、时点读取器和近实时变更。它是可检查的教学系统，
不是 Apache Lucene API 或文件格式的兼容实现。

## 学习模式

### 机制教程

通过[十一章教程](tutorial/index.md)从概念与运行时路径理解分析、索引、存储、
近实时变更、查询语言、评分、合并与文档一次执行。

### 自主重建

进入[三十阶段重建旅程](journey/index.md)，依次理解问题、测试契约、概念边界和
按机制分组的代码差异。

### Agent 带教

按照 [CLI 使用教程](agent-guide.md)，让 Codex 互动讲解、实现并验收一个 Stage。

## 安装

```bash
git clone https://github.com/system-in-miniature/mini-lucene.git
cd mini-lucene
uv sync --dev
```

需要 Python 3.12+ 与 [uv](https://docs.astral.sh/uv/)。

## 第一个实验

运行第 4 章给出的完整 CLI 实验：

```bash
uv run minilucene create demo-index --schema schema.json
uv run minilucene add demo-index doc-1.json doc-2.json
uv run minilucene search demo-index '"follower replicas"' \
  --default-field body --top-k 10 --highlight body
```

结果包含一个命中并高亮该短语。随后通过
[Lucene 机制映射](lucene-mapping.md)和[行为矩阵](behavior-matrix.md)，区分这个
微型实现与生产 Lucene 的语义边界。
