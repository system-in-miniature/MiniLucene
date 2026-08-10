# MiniLucene Tutorial

> [Chinese edition](zh/index.md)

MiniLucene is a compact Python reference implementation for learning how
lexical search connects schemas, analyzers, positional inverted indexes, BM25,
immutable segments, point-in-time readers, and near-real-time mutation. It is
an inspectable teaching system, not an Apache Lucene API or file-format clone.

## Learning modes

### Mechanism Tutorial

Use the [eleven-chapter tutorial](tutorial/index.md) for concept-first study of
analysis, indexing, storage, near-real-time mutation, query language, scoring,
merge, and document-at-a-time execution.

### Self-Guided Rebuild

Use the [thirty-stage Journey](journey/index.md) to understand each problem,
test contract, concept boundary, and grouped code diff in a browser.

### Agent-Guided Rebuild

Use the [CLI guide](agent-guide.md) when you want Codex to teach, implement,
explain, and verify one Stage interactively.

## Install

```bash
git clone https://github.com/system-in-miniature/mini-lucene.git
cd mini-lucene
uv sync --dev
```

Python 3.12+ and [uv](https://docs.astral.sh/uv/) are required.

## First experiment

Run the complete CLI experiment from Chapter 4:

```bash
uv run minilucene create demo-index --schema schema.json
uv run minilucene add demo-index doc-1.json doc-2.json
uv run minilucene search demo-index '"follower replicas"' \
  --default-field body --top-k 10 --highlight body
```

The result contains one hit with the phrase highlighted. Chapter 4 provides
the complete fixtures. Then use the [Lucene mapping](lucene-mapping.md) and
[behavior matrix](behavior-matrix.md) to separate this miniature's mechanisms
from production Lucene behavior.
