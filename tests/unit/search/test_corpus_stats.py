import tracemalloc

from minilucene.index.postings import MemorySegment, Posting
from minilucene.query import MatchAllQuery, TermQuery
from minilucene.schema import Schema, TextField
from minilucene.search.reader import ReaderView
from tests.helpers.corpus import build_multi_segment_reader


def test_corpus_stats_span_segments_and_only_live_documents():
    reader = build_multi_segment_reader(
        segments=(("kafka kafka", "rabbit"), ("kafka replicas",)),
        deleted=((1,), ()),
    )
    stats = reader.corpus_stats
    assert stats.live_doc_count == 2
    assert stats.doc_frequency("body", "kafka") == 2
    assert stats.average_length("body") == 2.0


def test_reader_translates_segment_local_ids_to_snapshot_ids_and_addresses():
    reader = build_multi_segment_reader(
        segments=(("alpha", "deleted"), ("alpha",)),
        deleted=((1,), ()),
    )
    assert [posting.doc_id for posting in reader.postings("body", "alpha")] == [
        0,
        2,
    ]
    assert reader.address(0).segment_generation == 1
    assert reader.address(2).segment_generation == 2
    assert reader.address(2).local_doc_id == 0


def test_match_all_and_term_queries_exclude_deleted_documents():
    reader = build_multi_segment_reader(
        segments=(("alpha", "alpha"),),
        deleted=((0,),),
    )
    assert reader.match(MatchAllQuery()) == {1}
    assert reader.match(TermQuery("body", "alpha")) == {1}


def test_stored_fields_and_lengths_resolve_through_snapshot_address():
    reader = build_multi_segment_reader(
        segments=(("one two",), ("three",)),
        deleted=((), ()),
    )
    assert reader.stored_fields(1) == {"body": "three"}
    assert reader.field_length("body", 0) == 2
    assert reader.field_length("body", 1) == 1


def test_field_length_does_not_allocate_a_max_doc_sized_default():
    max_doc = 100_000
    reader = ReaderView(
        Schema(body=TextField(stored=False)),
        (
            MemorySegment(
                generation=1,
                max_doc=max_doc,
                postings={},
                stored_documents=(),
                field_lengths={"body": (1,) * max_doc},
            ),
        ),
        (frozenset({max_doc - 1}),),
    )

    tracemalloc.start()
    try:
        assert reader.field_length("body", max_doc - 1) == 1
        _, peak_bytes = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    assert peak_bytes < 200_000


class CountingPostings:
    def __init__(self, values):
        self.values = tuple(values)
        self.item_accesses = 0

    def __len__(self):
        return len(self.values)

    def __getitem__(self, index):
        self.item_accesses += 1
        return self.values[index]

    def __iter__(self):
        for value in self.values:
            self.item_accesses += 1
            yield value


def test_phrase_lookup_is_sublinear_in_the_posting_list_length():
    max_doc = 4_096
    postings = CountingPostings(
        Posting(doc_id, 1, (0,)) for doc_id in range(max_doc)
    )
    reader = ReaderView(
        Schema(body=TextField(stored=False)),
        (
            MemorySegment(
                generation=1,
                max_doc=max_doc,
                postings={"body": {"needle": postings}},
                stored_documents=(),
                field_lengths={"body": (1,) * max_doc},
            ),
        ),
        (frozenset({max_doc - 1}),),
    )
    postings.item_accesses = 0

    assert reader.has_phrase(
        "body", ("needle",), (0,), max_doc - 1
    )
    assert postings.item_accesses <= 20
