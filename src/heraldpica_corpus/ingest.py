"""Build normalized corpus JSONL documents from source manifests."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Iterable

from .clean import normalize_text, paragraph_spans


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def clean_record(record: dict[str, Any], *, raw_text: str | None = None) -> dict[str, Any]:
    """Normalize one source record and preserve bibliographic/provenance fields."""
    if not isinstance(record, dict):
        raise ValueError("corpus record must be an object")
    text = raw_text if raw_text is not None else record.get("raw_text")
    if not isinstance(text, str):
        raise ValueError("corpus record requires raw_text or a readable text_file")
    metadata = dict(record.get("metadata") or {})
    for name in ("doc_id", "work_id", "edition_id", "source_asset_id", "license_status"):
        value = record.get(name, metadata.get(name))
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"corpus record requires {name}")
        metadata[name] = value
    cleaned = normalize_text(text)
    return {
        "schema_version": "heraldpica-corpus-document-v1",
        "doc_id": str(record.get("doc_id", metadata["doc_id"])),
        "work_id": str(record.get("work_id", metadata["work_id"])),
        "edition_id": str(record.get("edition_id", metadata["edition_id"])),
        "source_asset_id": str(record.get("source_asset_id", metadata["source_asset_id"])),
        "license_status": str(record.get("license_status", metadata["license_status"])),
        "metadata": metadata,
        "source_sha256": _sha256(text),
        "text": cleaned,
        "char_count": len(cleaned),
        "paragraphs": paragraph_spans(cleaned),
    }


def build_corpus_jsonl(
    manifest_rows: Iterable[dict[str, Any]],
    output_path: str | Path,
    *,
    manifest_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Normalize manifest rows and write corpus documents one per line.

    Rows may embed ``raw_text`` or point to ``text_file``.  Empty normalized
    documents are counted and skipped rather than written as fake content.
    """
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    directory = Path(manifest_dir).resolve() if manifest_dir else Path.cwd()
    written = 0
    total_chars = 0
    skipped_empty = 0
    source_files: list[str] = []
    with output.open("w", encoding="utf-8", newline="\n") as handle:
        for row in manifest_rows:
            raw_text = row.get("raw_text")
            text_file = row.get("text_file")
            if raw_text is None and isinstance(text_file, str):
                path = Path(text_file)
                if not path.is_absolute():
                    path = directory / path
                raw_text = path.read_text(encoding="utf-8")
                source_files.append(str(path))
            document = clean_record(row, raw_text=raw_text)
            if not document["text"]:
                skipped_empty += 1
                continue
            handle.write(json.dumps(document, ensure_ascii=False, separators=(",", ":")) + "\n")
            written += 1
            total_chars += document["char_count"]
    return {
        "schema_version": "heraldpica-corpus-build-v1",
        "documents_written": written,
        "characters_written": total_chars,
        "skipped_empty": skipped_empty,
        "source_files": source_files,
        "output": str(output),
    }
