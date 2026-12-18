"""Deterministic text normalization for Chinese classical corpus inputs.

Ported from the legacy cleaner's punctuation/whitespace policy without
copying repository paths or model code.  Paragraph spans are offsets into
the normalized text returned by ``normalize_text``.
"""
from __future__ import annotations

import html
import re
import unicodedata

PUNCT_LABELS = {
    "，": "COMMA",
    "。": "PERIOD",
    "？": "QUESTION",
    "：": "COLON",
    "；": "SEMICOLON",
    "、": "ENUM",
}
DROP_CHARS = set('"\'“”‘’「」『』《》〈〉（）()[]【】〔〕{}<>…—·﹏')
ASCII_TO_FULLWIDTH = str.maketrans(
    {",": "，", ".": "。", "?": "？", ":": "：", ";": "；", "!": "。", "！": "。"}
)


def normalize_text(text: str) -> str:
    """Normalize annotated source text while preserving original characters."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    value = html.unescape(text).replace("\ufeff", "")
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    value = value.translate(ASCII_TO_FULLWIDTH)
    value = re.sub(r"[ \t\u3000]+", "", value)
    allowed = set(PUNCT_LABELS) | {"\n"}
    value = "".join(
        ch
        for ch in value
        if ch not in DROP_CHARS
        and (not unicodedata.category(ch).startswith("P") or ch in allowed)
    )
    replacements = {"，，": "，", "。。": "。", "？？": "？", "、、": "、", "：：": "：", "；；": "；"}
    changed = True
    while changed:
        changed = False
        for old, new in replacements.items():
            if old in value:
                value = value.replace(old, new)
                changed = True
    lines = [line.strip() for line in value.split("\n")]
    return "\n".join(line for line in lines if line)


def paragraph_spans(normalized_text: str) -> list[dict[str, object]]:
    """Return paragraph character ranges in normalized-text coordinates."""
    spans: list[dict[str, object]] = []
    cursor = 0
    for line in normalized_text.split("\n"):
        if line:
            spans.append({"start": cursor, "end": cursor + len(line), "text": line})
        cursor += len(line) + 1
    return spans
