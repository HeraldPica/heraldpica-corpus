from __future__ import annotations

import json
from pathlib import Path

import pytest

from heraldpica_corpus import (
    BibliographicRecord,
    align_editions,
    build_corpus_jsonl,
    clean_record,
    normalize_text,
    paragraph_spans,
)


def test_normalize_preserves_chars_collapses_repeated_punctuation_and_empty() -> None:
    raw = " 甲，乙，，丙！！ \r\n\n 丁？\n"
    assert normalize_text(raw) == "甲，乙，丙。\n丁？"
    assert normalize_text(" \t\r\n ") == ""
    assert normalize_text("甲乙") == "甲乙"


def test_paragraph_offsets_point_into_normalized_text() -> None:
    text = normalize_text("甲\n乙丙\n\n丁")
    spans = paragraph_spans(text)
    assert [text[span["start"] : span["end"]] for span in spans] == ["甲", "乙丙", "丁"]
    assert [span["text"] for span in spans] == ["甲", "乙丙", "丁"]


def test_clean_record_preserves_bibliography_and_rejects_missing_source() -> None:
    record = {
        "doc_id": "doc:demo/work-1/ed-a/p1",
        "work_id": "work:demo",
        "edition_id": "edition:demo-a",
        "source_asset_id": "asset:text/demo-a/p1@1",
        "license_status": "project-owned-test-fixture",
        "metadata": {"title": "示例", "author": "unknown", "volume": "一"},
        "raw_text": "何 等 為 十 二，，\n一者本為癡。",
    }
    doc = clean_record(record)
    assert doc["text"] == "何等為十二，\n一者本為癡。"
    assert doc["char_count"] == len(doc["text"])
    assert doc["source_asset_id"] == record["source_asset_id"]
    assert doc["metadata"]["title"] == "示例"
    with pytest.raises(ValueError, match="source_asset_id"):
        clean_record({"doc_id": "d", "work_id": "w", "edition_id": "e", "raw_text": "甲"})


def test_edition_alignment_reconstructs_both_sides_and_marks_unknown_truth() -> None:
    alignment = align_editions("甲乙丙丁。", "甲丙戊丁。")
    assert alignment["is_ground_truth_claim"] is False
    reference = "".join(block["reference_text"] for block in alignment["blocks"])
    target = "".join(block["target_text"] for block in alignment["blocks"])
    assert reference == "甲乙丙丁。" and target == "甲丙戊丁。"
    assert any(block["op"] != "equal" for block in alignment["blocks"])
    record = BibliographicRecord("work:demo", "示例", "edition:demo-a", "asset:text/demo@1", "test-only")
    assert record.as_dict()["title"] == "示例"


def test_build_corpus_writes_jsonl_and_skips_empty(tmp_path: Path) -> None:
    source = tmp_path / "source.txt"
    source.write_text("甲乙，，丙\n", encoding="utf-8")
    base = {
        "work_id": "work:demo", "edition_id": "edition:demo",
        "source_asset_id": "asset:text/demo@1", "license_status": "project-owned-test-fixture",
    }
    rows = [
        {**base, "doc_id": "doc:demo/1", "text_file": "source.txt"},
        {**base, "doc_id": "doc:demo/2", "raw_text": " \t\n"},
    ]
    summary = build_corpus_jsonl(rows, tmp_path / "corpus.jsonl", manifest_dir=tmp_path)
    assert summary["documents_written"] == 1 and summary["skipped_empty"] == 1
    written = [json.loads(line) for line in (tmp_path / "corpus.jsonl").read_text(encoding="utf-8").splitlines()]
    assert written[0]["text"] == "甲乙，丙" and written[0]["doc_id"] == "doc:demo/1"
