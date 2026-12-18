"""HeraldPica Corpus: source-preserving cleaning and bibliographic alignment."""

from .bibliography import BibliographicRecord, align_editions, bibliography_from_document
from .clean import normalize_text, paragraph_spans
from .ingest import build_corpus_jsonl, clean_record

__all__ = [
    "BibliographicRecord",
    "align_editions",
    "bibliography_from_document",
    "build_corpus_jsonl",
    "clean_record",
    "normalize_text",
    "paragraph_spans",
]
