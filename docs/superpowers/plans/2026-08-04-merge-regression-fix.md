# Segment Merge Regression Fix Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. The user explicitly requires in-place execution and no Git commit.

**Goal:** Remove the segment-size-dependent query slowdown exposed when five immutable segments are merged into one, without changing query semantics, public APIs, or the on-disk format.

**Architecture:** Keep the current reader/scorer design. Remove an eager per-hit fallback allocation in field-length lookup, and replace phrase posting lookup's per-candidate linear scan with binary search over the already sorted posting tuples.

**Tech Stack:** Python 3.12, pytest, cProfile, existing `bench` harness.

---

### Task 1: Add algorithmic regression tests

**Files:**
- Modify: `tests/unit/search/test_corpus_stats.py`

- [x] Add a `tracemalloc` test proving repeated field-length lookup does not allocate a tuple proportional to `segment.max_doc` when the field exists.
- [x] Add an instrumented posting sequence test proving phrase lookup reaches a late doc in logarithmic rather than linear item accesses.
- [x] Run both tests and confirm they fail on the current implementation for the intended reasons.

### Task 2: Apply the minimal reader fix

**Files:**
- Modify: `src/minilucene/search/reader.py`

- [x] Split field-length mapping lookup from fallback selection so Python does not eagerly construct `(0,) * segment.max_doc`.
- [x] Use `bisect_left(..., key=...)` to locate a phrase candidate in each sorted posting list, preserving the same exact-position check.
- [x] Run the two focused tests and the existing search/merge tests.

### Task 3: Verify and record evidence

**Files:**
- Create: `bench/results/2026-08-04-postfix/diagnosis.md`
- Create: `bench/results/2026-08-04-postfix/results.json`
- Create: `bench/results/2026-08-04-postfix/report.md`
- Modify: `project_reports/candidates/mini-lucene.md` in the resume workspace

- [x] Run the full pytest suite and require zero failures.
- [x] Run only the five-segment-to-one-segment evidence benchmark using the existing document generator, warmup count, formal rounds, and query cases.
- [x] Record the profile-backed root cause, pre/postfix comparison, environment, raw samples, and remaining limitations.
- [x] Append the requested candidate-report section with `pending-commit`; do not update `snapshot_commit` and do not commit.
- [x] Run `git diff --check` and review both repositories' status/diffs.
