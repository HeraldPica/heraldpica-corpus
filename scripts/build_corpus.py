"""CLI: normalize a corpus input manifest to documents JSONL; no model imports."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from heraldpica_corpus import build_corpus_jsonl


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, help="JSONL rows with metadata plus raw_text or text_file")
    parser.add_argument("--output", required=True)
    args = parser.parse_args(argv)
    manifest = Path(args.manifest).resolve()
    rows = [
        json.loads(line)
        for line in manifest.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    summary = build_corpus_jsonl(rows, args.output, manifest_dir=manifest.parent)
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
