from __future__ import annotations

import argparse
from pathlib import Path

from .pipeline import run_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract structured contract data from the Track 1 PDF.")
    parser.add_argument("--pdf", type=Path, default=Path("data/Track1_Sample_Contract.pdf"))
    parser.add_argument("--schema", type=Path, default=Path("data/Track1_Extraction_Schema.json"))
    parser.add_argument("--out", type=Path, default=Path("outputs/extraction.json"))
    parser.add_argument("--vector-out", type=Path, default=Path("outputs/vector_store.json"))
    args = parser.parse_args()

    result = run_pipeline(args.pdf, args.schema, args.out, args.vector_out)
    print(f"Wrote {args.out} with {len(result['validation_notes'])} validation notes.")


if __name__ == "__main__":
    main()
