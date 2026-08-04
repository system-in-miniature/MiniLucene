from __future__ import annotations

import pytest

from bench.common import latency_summary, throughput_summary
from bench.run import (
    benchmark_parameters,
    generate_document,
    materialize_documents,
    query_cases,
    result_directory,
)


def test_latency_summary_uses_nearest_rank_percentiles() -> None:
    summary = latency_summary([1.0, 2.0, 3.0, 4.0, 100.0])

    assert summary == {
        "samples": 5,
        "median_ms": 3.0,
        "p50_ms": 3.0,
        "p95_ms": 100.0,
        "p99_ms": 100.0,
    }


def test_throughput_summary_reports_median_and_full_spread() -> None:
    summary = throughput_summary([10.0, 20.0, 30.0, 40.0, 50.0])

    assert summary == {
        "samples": 5,
        "median": 30.0,
        "spread": 40.0,
        "minimum": 10.0,
        "maximum": 50.0,
    }


def test_corpus_and_queries_are_deterministic_and_cover_required_types() -> None:
    assert generate_document(42, seed=20260804) == generate_document(42, seed=20260804)
    assert {case.name for case in query_cases()} == {
        "term",
        "boolean_and",
        "boolean_or",
        "phrase",
    }


def test_full_protocol_keeps_one_query_call_per_round() -> None:
    assert benchmark_parameters(quick=False)["calls_per_round"] == 1


def test_documents_are_materialized_before_timing() -> None:
    documents = materialize_documents(3)

    assert isinstance(documents, tuple)
    assert documents == tuple(generate_document(index) for index in range(3))


def test_result_directory_rejects_path_traversal(tmp_path) -> None:
    with pytest.raises(ValueError, match="directory name"):
        result_directory(tmp_path, "../escape")
