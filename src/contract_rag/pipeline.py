from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft7Validator, FormatChecker

from .chunking import chunk_document, extract_pages
from .extractor import build_extraction
from .retrieval import VectorStore


def run_pipeline(pdf_path: Path, schema_path: Path, output_path: Path, vector_path: Path | None = None) -> dict[str, Any]:
    pages = extract_pages(pdf_path)
    chunks = chunk_document(pages)
    store = VectorStore(chunks)
    result = build_extraction(store)

    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    validator = Draft7Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(result), key=lambda error: list(error.path))
    if errors:
        for error in errors:
            path = ".".join(str(part) for part in error.path) or "$"
            result["validation_notes"].append(
                {
                    "field": path,
                    "issue": f"Schema validation error: {error.message}",
                    "severity": "high",
                }
            )
        errors = sorted(validator.iter_errors(result), key=lambda error: list(error.path))
        if errors:
            raise ValueError("Extraction still fails schema validation after validation_notes were added.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    if vector_path:
        vector_path.parent.mkdir(parents=True, exist_ok=True)
        store.dump(vector_path)
    return result
