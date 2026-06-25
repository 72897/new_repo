# PROMPTS.md

## 1. The Architecture Prompt

Build a small RAG pipeline for the CloudWayZ Track 1 assignment. It must ingest the attached contract PDF, chunk it in a way that preserves tables and multi-page clauses, retrieve evidence with a vector store, extract JSON matching the provided schema exactly, and validate bad or suspicious output by adding factual notes to `validation_notes`. The solution should be runnable from a public GitHub repo without secrets, so avoid requiring paid APIs for the core path. Pay special attention to conflicting or overriding contract terms rather than taking the first plausible value.

## 2. The Refinement Loop

### Example 1: Fee extraction

Original AI-flawed output:

```json
{
  "fees": {
    "headline_fee": 75000,
    "total_payable": 75000,
    "currency": "USD"
  },
  "validation_notes": []
}
```

What was wrong:

The model used the first fee it saw in Section 4.1 and ignored Section 4.3, where the contract defines the True Effective Fee as USD 82,500 after surcharge and onboarding fee. It also missed the explicit instruction that references to "Fee" should mean the True Effective Fee.

Fix:

The extractor now returns `headline_fee: 75000` and `total_payable: 82500`. The validator adds a high-severity note explaining the conflict between the headline fee and True Effective Fee.

### Example 2: Termination notice

Original AI-flawed output:

```json
{
  "termination": {
    "notice_days_general": 30,
    "notice_days_managed_services": 30
  }
}
```

What was wrong:

The model copied Section 11.1 and ignored Schedule B.3, which specifically overrides managed services termination notice to sixty days.

Fix:

The pipeline now retrieves termination evidence from both the body and Schedule B. It outputs `notice_days_general: 30` and `notice_days_managed_services: 60`, with a validation note describing the override.

### Example 3: Signatory title

Original AI-flawed output:

```json
{
  "parties": {
    "client": {
      "signatory_name": "Aarav Mehta",
      "signatory_title": "Chief Financial Officer (CFO)"
    }
  }
}
```

What was wrong:

The opening signatory block says Aarav Mehta is CFO, but the execution block says Chief Operating Officer (COO). Returning either title without a note hides a real conflict.

Fix:

The extractor uses the executed signature block title and the validator records the CFO versus COO mismatch in `validation_notes`.

## 3. The AI Blindspot Note

The AI consistently wanted to flatten the contract into one clean answer. That is dangerous for legal extraction because the right answer is often "this field has an override or conflict." The main blindspots were first-mention bias on fees, ignoring schedule precedence, treating `05/06/2026` as an unambiguous date, and returning an empty `validation_notes` array even when the source contained contradictions. The final code treats validation notes as part of the answer, not as an afterthought.
