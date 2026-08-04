from __future__ import annotations

import argparse
import json
import tempfile
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from bench.common import environment_snapshot, latency_summary, throughput_summary
from minilucene import Index, KeywordField, Schema, TextField
from minilucene.query import BooleanClause, BooleanQuery, Occur, PhraseQuery, TermQuery
from minilucene.writer import FlushPolicy

SEED = 20260804
FORMAL_ROUNDS = 5
VOCABULARY = (
    "search",
    "engine",
    "index",
    "segment",
    "query",
    "ranking",
    "storage",
    "python",
    "document",
    "token",
    "distributed",
    "system",
    "vector",
    "filter",
    "merge",
    "reader",
)


@dataclass(frozen=True, slots=True)
class QueryCase:
    name: str
    query: object


def generate_document(document_id: int, *, seed: int = SEED) -> dict[str, str]:
    offset = (document_id * 1103515245 + seed) & 0x7FFFFFFF
    words = [VOCABULARY[(offset + step * 7) % len(VOCABULARY)] for step in range(10)]
    if document_id % 5 == 0:
        words[0] = "search"
    if document_id % 7 == 0:
        words[1] = "engine"
    if document_id % 11 == 0:
        words[2:4] = ["distributed", "system"]
    return {"id": f"doc-{document_id:06d}", "body": " ".join(words)}


def materialize_documents(document_count: int) -> tuple[dict[str, str], ...]:
    return tuple(
        generate_document(document_id) for document_id in range(document_count)
    )


def result_directory(repository: Path, label: str) -> Path:
    if not label or label in {".", ".."} or Path(label).name != label:
        raise ValueError("output date must be a single directory name")
    return repository / "bench" / "results" / label


def query_cases() -> tuple[QueryCase, ...]:
    return (
        QueryCase("term", TermQuery("body", "search")),
        QueryCase(
            "boolean_and",
            BooleanQuery(
                (
                    BooleanClause(Occur.MUST, TermQuery("body", "search")),
                    BooleanClause(Occur.MUST, TermQuery("body", "engine")),
                )
            ),
        ),
        QueryCase(
            "boolean_or",
            BooleanQuery(
                (
                    BooleanClause(Occur.SHOULD, TermQuery("body", "search")),
                    BooleanClause(Occur.SHOULD, TermQuery("body", "engine")),
                )
            ),
        ),
        QueryCase("phrase", PhraseQuery("body", ("distributed", "system"))),
    )


def benchmark_parameters(*, quick: bool) -> dict[str, object]:
    return {
        "scales": (200, 500) if quick else (10_000, 50_000),
        "query_documents": 1_000 if quick else 50_000,
        "calls_per_round": 1,
    }


def _schema() -> Schema:
    return Schema(id=KeywordField(stored=True), body=TextField(stored=False))


def _build(
    path: Path,
    document_count: int,
    *,
    segments: int = 1,
    documents: tuple[dict[str, str], ...] | None = None,
) -> Index:
    index = Index.create(path, _schema())
    per_segment = max(1, document_count // segments)
    policy = FlushPolicy(max_documents=document_count + 1, max_postings=10_000_000)
    with index.writer(flush_policy=policy) as writer:
        source = documents or materialize_documents(document_count)
        for document_id, document in enumerate(source):
            writer.add_document(**document)
            if segments > 1 and (document_id + 1) % per_segment == 0:
                writer.flush()
        writer.commit()
    return index


def benchmark_indexing(scales: tuple[int, ...]) -> list[dict[str, object]]:
    results = []
    for document_count in scales:
        documents = materialize_documents(document_count)
        runs = []
        for iteration in range(FORMAL_ROUNDS + 1):
            with tempfile.TemporaryDirectory(prefix="minilucene-index-") as directory:
                started = time.perf_counter()
                index = _build(
                    Path(directory) / "index",
                    document_count,
                    documents=documents,
                )
                index.close()
                elapsed = time.perf_counter() - started
            if iteration:
                runs.append(
                    {
                        "seconds": elapsed,
                        "docs_per_second": document_count / elapsed,
                    }
                )
        summary = throughput_summary([run["docs_per_second"] for run in runs])
        results.append(
            {
                "documents": document_count,
                "warmup_rounds": 1,
                "formal_rounds": FORMAL_ROUNDS,
                "runs": runs,
                "docs_per_second": summary,
            }
        )
    return results


def _measure_queries(reader, *, calls_per_round: int) -> list[dict[str, object]]:
    output = []
    for case in query_cases():
        for _ in range(calls_per_round):
            reader.search(case.query, top_k=10)
        samples = []
        hit_count = None
        for _round in range(FORMAL_ROUNDS):
            for _ in range(calls_per_round):
                started = time.perf_counter_ns()
                result = reader.search(case.query, top_k=10)
                samples.append((time.perf_counter_ns() - started) / 1_000_000)
                hit_count = result.total_hits
        output.append(
            {
                "query": case.name,
                "total_hits": hit_count,
                "warmup_rounds": 1,
                "formal_rounds": FORMAL_ROUNDS,
                "calls_per_round": calls_per_round,
                "raw_latency_ms": samples,
                "latency": latency_summary(samples),
            }
        )
    return output


def benchmark_queries(
    document_count: int, *, calls_per_round: int
) -> list[dict[str, object]]:
    with tempfile.TemporaryDirectory(prefix="minilucene-query-") as directory:
        index = _build(Path(directory) / "index", document_count)
        with index.open_reader() as reader:
            results = _measure_queries(reader, calls_per_round=calls_per_round)
        index.close()
    return results


def benchmark_merge(
    document_count: int, *, calls_per_round: int
) -> list[dict[str, object]]:
    with tempfile.TemporaryDirectory(prefix="minilucene-merge-") as directory:
        index = _build(Path(directory) / "index", document_count, segments=5)
        with index.open_reader() as reader:
            before_segments = len(reader.snapshot.segments)
            before = _measure_queries(reader, calls_per_round=calls_per_round)
        with index.writer() as writer:
            writer.merge(writer.segment_generations)
            writer.commit()
        with index.open_reader() as reader:
            after_segments = len(reader.snapshot.segments)
            after = _measure_queries(reader, calls_per_round=calls_per_round)
        index.close()
    combined = []
    for left, right in zip(before, after, strict=True):
        before_median = left["latency"]["median_ms"]
        after_median = right["latency"]["median_ms"]
        combined.append(
            {
                "query": left["query"],
                "segments_before": before_segments,
                "segments_after": after_segments,
                "before": left,
                "after": right,
                "median_speedup": before_median / after_median,
            }
        )
    return combined


def _report(payload: dict[str, object]) -> str:
    env = payload["environment"]
    lines = [
        "# MiniLucene benchmark report",
        "",
        "> 教学实现的方法论基准，不与生产系统对比绝对值。核心产出是同机、同协议下的相对对比；绝对值仅作本次记录。",
        "",
        "## Environment",
        "",
        f"- Kernel: `{env['kernel']}`; WSL2: `{env['wsl2']}`; Python: `{env['python'].splitlines()[0]}`",
        f"- Memory: `{env['memory']}`; logical CPUs: `{env['logical_cpus']}`",
        f"- Power disclaimer: {env['power_state']}",
        "- Full `lscpu` output and environment snapshot are embedded in `results.json`.",
        "",
        "## Index build throughput",
        "",
        "| Documents | Median docs/s | Spread (max-min) | Min | Max |",
        "|---:|---:|---:|---:|---:|",
    ]
    for item in payload["experiments"]["indexing"]:
        stats = item["docs_per_second"]
        lines.append(
            f"| {item['documents']:,} | {stats['median']:.1f} | {stats['spread']:.1f} | {stats['minimum']:.1f} | {stats['maximum']:.1f} |"
        )
    lines += [
        "",
        "## Query latency",
        "",
        "| Query | p50 ms | p95 ms | p99 ms | Hits |",
        "|---|---:|---:|---:|---:|",
    ]
    for item in payload["experiments"]["queries"]:
        stats = item["latency"]
        lines.append(
            f"| {item['query']} | {stats['p50_ms']:.3f} | {stats['p95_ms']:.3f} | {stats['p99_ms']:.3f} | {item['total_hits']:,} |"
        )
    lines += [
        "",
        "## Segment merge comparison",
        "",
        "| Query | Segments | Before median ms | After median ms | Speedup |",
        "|---|---:|---:|---:|---:|",
    ]
    for item in payload["experiments"]["merge"]:
        lines.append(
            f"| {item['query']} | {item['segments_before']} -> {item['segments_after']} | {item['before']['latency']['median_ms']:.3f} | {item['after']['latency']['median_ms']:.3f} | {item['median_speedup']:.2f}x |"
        )
    lines += [
        "",
        "## Method and limits",
        "",
        "Each point uses one warmup round and five formal rounds. Query percentiles use all recorded per-call samples and nearest-rank p50/p95/p99. Index throughput reports the median and full min-to-max spread across five independent builds. Setup is excluded from query timing. Fixed synthetic seed: `20260804`.",
        "",
        "This single-machine Python teaching kernel is sensitive to host scheduling, filesystem cache, WSL2 virtualization, and uncontrolled power/thermal state. It does not establish production capacity or parity with Apache Lucene.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--quick", action="store_true", help="small smoke run, not evidence"
    )
    parser.add_argument(
        "--output-date", help="result directory name; defaults to UTC date"
    )
    options = parser.parse_args()
    repository = Path(__file__).resolve().parents[1]
    parameters = benchmark_parameters(quick=options.quick)
    scales = parameters["scales"]
    query_documents = parameters["query_documents"]
    calls_per_round = parameters["calls_per_round"]
    payload = {
        "project": "MiniLucene",
        "kind": "smoke" if options.quick else "evidence",
        "seed": SEED,
        "created_at_utc": datetime.now(UTC).isoformat(),
        "environment": environment_snapshot(repository),
        "protocol": {
            "warmup_rounds": 1,
            "formal_rounds": FORMAL_ROUNDS,
            "index_scales": list(scales),
            "query_documents": query_documents,
            "calls_per_round": calls_per_round,
        },
        "experiments": {
            "indexing": benchmark_indexing(scales),
            "queries": benchmark_queries(
                query_documents, calls_per_round=calls_per_round
            ),
            "merge": benchmark_merge(query_documents, calls_per_round=calls_per_round),
        },
    }
    date = options.output_date or datetime.now(UTC).date().isoformat()
    destination = result_directory(repository, date)
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "results.json").write_text(json.dumps(payload, indent=2) + "\n")
    (destination / "report.md").write_text(_report(payload))
    print(destination)


if __name__ == "__main__":
    main()
