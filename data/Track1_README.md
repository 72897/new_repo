# Track 1 — Sample Document Pack

You're building a small RAG system that extracts structured data from a messy legal contract. Here's what you've been given.

---

## Files

| File | Purpose |
|---|---|
| `Track1_Sample_Contract.pdf` | The contract your pipeline must process. Realistic, ~8 pages, with tables, cross-references, and the kind of mess real B2B contracts have. |
| `Track1_Extraction_Schema.json` | The JSON schema your extraction agent must produce. Use it to constrain your LLM output. |
| `Track1_README.md` | This file. |

---

## What to build

1. **Ingestion + chunking pipeline.** Convert the PDF into something your retrieval layer can use. Naive token-splitting is going to hurt you here — the document has tables, multi-page clauses, and cross-references. Think about what a chunk should preserve.

2. **Retrieval layer.** Vector store of your choice — FAISS, Chroma, pgvector, Pinecone, whatever you can stand up in 24 hours.

3. **Extraction agent.** Given a question (or the full schema), retrieve relevant chunks and produce structured JSON matching `Track1_Extraction_Schema.json`. The schema is strict — your output should validate cleanly against it.

4. **Validator agent.** This is the one that separates good submissions from great ones. When the LLM returns something that looks wrong — a hallucinated value, a number that contradicts another part of the document, a missing required field — your validator should catch it. The `validation_notes` array in the schema is where this surfaces.

---

## How we'll evaluate

We have a hidden ground-truth extraction for this document. We'll diff your output against it and look at:

- How many of the **easy fields** you got right (party names, effective date, milestone IDs)
- How many of the **hard fields** you got right — the ones where the contract is ambiguous, contradicts itself, or expresses values in unusual ways
- Whether your `validation_notes` array surfaces the contradictions we know are in the document, or whether your pipeline just silently picked one and moved on
- How your chunker handles tables and clauses that span pages

Don't over-engineer. A working pipeline with thoughtful validation beats a sophisticated pipeline that confidently returns wrong answers.

---

## A note on the document

This is a synthetic contract written for the challenge. It is intentionally realistic in tone but does not represent a real agreement. Any resemblance to actual contracts is incidental. CloudWayZ Solutions LLP and Nordhaven Analytics Inc. as depicted here are fictional entities for the purpose of this exercise.

---

## And, as always

Your `PROMPTS.md` file is required. Document how you worked with AI on this — especially the **Refinement Loop** section. The contract has things in it that AI tools commonly get wrong. We want to see whether you noticed.
