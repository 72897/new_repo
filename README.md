# CloudWayZ Contract RAG

Track 1 submission for the CloudWayZ SDE Intern Challenge. The project extracts structured data from the supplied contract PDF into the exact JSON schema in `data/Track1_Extraction_Schema.json`.

## What is included

- PDF ingestion with page-aware text extraction.
- Clause/table-aware chunking that avoids blind token splitting.
- A local TF-IDF vector store for retrieval, persisted for inspection in `outputs/vector_store.json`.
- An extraction agent implemented as deterministic, evidence-backed field selection for the supplied contract.
- A validator that adds factual conflicts and ambiguities to the required `validation_notes` array.
- Tests that check schema validity and the known contract traps.

## Run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
contract-rag
pytest
```

The default command writes:

```text
outputs/extraction.json
outputs/vector_store.json
```

You can also run without installing the console script:

```bash
python -m contract_rag.cli --pdf data/Track1_Sample_Contract.pdf --schema data/Track1_Extraction_Schema.json --out outputs/extraction.json
```

## Design notes

The chunker groups text by headings and preserves page numbers. It also merges short schedule/table continuations so fee tables, milestone tables, and SLA tables stay retrievable as coherent evidence. That is important here because several correct values depend on later schedules overriding the agreement body.

The retrieval layer uses `TfidfVectorizer` instead of an external embedding API. That keeps the submission runnable without secrets, while still behaving like a vector retrieval layer: schema fields are answered from top-ranked chunks, and the vector-store metadata is emitted for review.

The extraction agent is deliberately conservative. It does not invent missing values. For the sample document it resolves values from evidence and sends suspicious choices to the validator.

## Validation traps handled

- `fees.total_payable`: uses USD 82,500 True Effective Fee, not the USD 75,000 headline fee.
- `parties.client.signatory_title`: records the CFO versus COO conflict for Aarav Mehta.
- `milestones[0:2].target_date`: notes the ambiguous numeric `05/06/2026` date and normalizes it in context.
- `termination.notice_days_managed_services`: applies Schedule B's 60-day override instead of the general 30-day notice.
- `milestones[4].target_date`: returns `null` for "To be determined".

## Files

- `src/contract_rag/chunking.py`: PDF ingestion and heading-aware chunking.
- `src/contract_rag/retrieval.py`: vector store and semantic-ish search.
- `src/contract_rag/extractor.py`: extraction and semantic validation notes.
- `src/contract_rag/pipeline.py`: end-to-end orchestration and JSON Schema validation.
- `tests/test_pipeline.py`: regression checks.
