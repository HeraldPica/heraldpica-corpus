"""Bibliographic identity and deterministic edition alignment."""
from __future__ import annotations

from dataclasses import asdict, dataclass
import difflib
from typing import Any

from .clean import normalize_text


@dataclass(frozen=True)
class BibliographicRecord:
    work_id: str
    title: str
    edition_id: str
    source_asset_id: str
    license_status: str
    volume: str = "unknown"
    page: str = "unknown"
    author: str = "unknown"
    repository: str = "unknown"

    def __post_init__(self) -> None:
        for name in ("work_id", "title", "edition_id", "source_asset_id", "license_status"):
            if not isinstance(getattr(self, name), str) or not getattr(self, name).strip():
                raise ValueError(f"bibliographic record requires {name}")

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def align_editions(reference: str, target: str) -> dict[str, Any]:
    """Character-level alignment of two edition texts after shared normalization.

    The block list reconstructs both normalized strings and exposes every
    replacement/insertion/deletion for review.  This does not assert which
    edition is correct.
    """
    left, right = normalize_text(reference), normalize_text(target)
    matcher = difflib.SequenceMatcher(None, left, right, autojunk=False)
    blocks: list[dict[str, Any]] = []
    matched = 0
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        blocks.append(
            {
                "op": tag,
                "reference_span": [i1, i2],
                "target_span": [j1, j2],
                "reference_text": left[i1:i2],
                "target_text": right[j1:j2],
            }
        )
        if tag == "equal":
            matched += i2 - i1
    return {
        "reference_length": len(left),
        "target_length": len(right),
        "matched_chars": matched,
        "blocks": blocks,
        "is_ground_truth_claim": False,
    }


def bibliography_from_document(document: dict[str, Any]) -> BibliographicRecord:
    metadata = document.get("metadata") or document
    return BibliographicRecord(
        work_id=str(metadata.get("work_id", "unknown")),
        title=str(metadata.get("title", "unknown")),
        edition_id=str(metadata.get("edition_id", "unknown")),
        source_asset_id=str(document.get("source_asset_id", "unknown")),
        license_status=str(document.get("license_status", "unknown")),
        volume=str(metadata.get("volume", "unknown")),
        page=str(metadata.get("page", "unknown")),
        author=str(metadata.get("author", "unknown")),
        repository=str(metadata.get("repository", "unknown")),
    )
