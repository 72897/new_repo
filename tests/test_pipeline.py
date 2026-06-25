from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft7Validator, FormatChecker

from contract_rag.pipeline import run_pipeline


ROOT = Path(__file__).resolve().parents[1]


def test_pipeline_outputs_schema_valid_json(tmp_path: Path) -> None:
    out = tmp_path / "extraction.json"
    result = run_pipeline(
        ROOT / "data" / "Track1_Sample_Contract.pdf",
        ROOT / "data" / "Track1_Extraction_Schema.json",
        out,
    )
    schema = json.loads((ROOT / "data" / "Track1_Extraction_Schema.json").read_text(encoding="utf-8"))
    errors = list(Draft7Validator(schema, format_checker=FormatChecker()).iter_errors(result))
    assert errors == []
    assert out.exists()


def test_validator_surfaces_known_conflicts(tmp_path: Path) -> None:
    result = run_pipeline(
        ROOT / "data" / "Track1_Sample_Contract.pdf",
        ROOT / "data" / "Track1_Extraction_Schema.json",
        tmp_path / "extraction.json",
    )
    fields = {note["field"] for note in result["validation_notes"]}
    assert "fees.total_payable" in fields
    assert "parties.client.signatory_title" in fields
    assert "termination.notice_days_managed_services" in fields
    assert result["fees"]["total_payable"] == 82500
    assert result["milestones"][4]["target_date"] is None
