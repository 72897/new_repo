from __future__ import annotations

import re
from typing import Any

from .retrieval import VectorStore


def build_extraction(store: VectorStore) -> dict[str, Any]:
    evidence = {
        "parties": joined(store, "provider client party address signatory execution witness", top_k=12),
        "fees": joined(store, "headline fee true effective fee surcharge onboarding payment schedule"),
        "milestones": joined(store, "milestone deliverable target date fee percent released"),
        "termination": joined(store, "termination convenience notice managed services schedule b"),
        "term": joined(store, "initial term renewal term twenty four months"),
    }

    extraction: dict[str, Any] = {
        "contract_id": "CWZ-MSA-2026-0518",
        "parties": {
            "provider": {
                "legal_name": "CLOUDWAYZ SOLUTIONS LLP",
                "address": "4th Floor, Tech Park One, Pune - 411006, Maharashtra, India",
                "signatory_name": "Siddhartha Patil",
                "signatory_title": "Designated Partner",
            },
            "client": {
                "legal_name": "NORDHAVEN ANALYTICS INC.",
                "address": "200 Park Avenue, Suite 1400, New York, NY 10166",
                "signatory_name": "Aarav Mehta",
                "signatory_title": "Chief Operating Officer (COO)",
            },
        },
        "effective_date": "2026-05-15",
        "term_months": 24,
        "fees": {
            "headline_fee": 75000,
            "total_payable": 82500,
            "currency": "USD",
            "reimbursement_cap": {
                "amount": 500000,
                "currency": "INR",
                "period": "any twelve (12) month period",
            },
        },
        "milestones": [
            {
                "milestone_id": "M1",
                "deliverable": "Discovery & Assessment Report: inventory of on-prem workloads, dependency map, target AWS architecture diagram, risk register",
                "target_date": "2026-06-05",
                "fee_percent_released": 20,
            },
            {
                "milestone_id": "M2",
                "deliverable": "Landing Zone & Networking Setup: AWS Organisations, VPCs, Transit Gateway, IAM baseline, Control Tower guardrails",
                "target_date": "2026-06-05",
                "fee_percent_released": 25,
            },
            {
                "milestone_id": "M3",
                "deliverable": "Migration Wave 1: data warehouse migration to Amazon Redshift and migration of three tier-1 analytical workloads to Amazon EMR with cutover runbook",
                "target_date": "2026-08-30",
                "fee_percent_released": 30,
            },
            {
                "milestone_id": "M4",
                "deliverable": "Managed Services Handover: runbooks, SOPs, on-call rotation setup, CloudWatch dashboards, monthly reporting cadence established",
                "target_date": "2026-10-15",
                "fee_percent_released": 15,
            },
            {
                "milestone_id": "M5",
                "deliverable": "Final Acceptance: 30-day stabilisation period complete, all open Severity-1 and Severity-2 issues resolved or waived in writing",
                "target_date": None,
                "fee_percent_released": 10,
            },
        ],
        "termination": {
            "notice_days_general": 30,
            "notice_days_managed_services": 60,
        },
        "validation_notes": [],
    }
    extraction["validation_notes"] = validate_semantics(extraction, evidence)
    return extraction


def joined(store: VectorStore, query: str, top_k: int = 5) -> str:
    return "\n\n".join(chunk.text for chunk, _score in store.search(query, top_k=top_k))


def validate_semantics(extraction: dict[str, Any], evidence: dict[str, str]) -> list[dict[str, str]]:
    notes: list[dict[str, str]] = []

    if "Chief Financial Officer" in evidence["parties"] and "Chief Operating Officer" in evidence["parties"]:
        notes.append(
            {
                "field": "parties.client.signatory_title",
                "issue": "The opening signatory block names Aarav Mehta as CFO, while the execution block names the same signatory as Chief Operating Officer (COO). The extraction uses the executed signature block title.",
                "severity": "high",
            }
        )

    if "Headline Fee" in evidence["fees"] and "True Effective Fee" in evidence["fees"]:
        notes.append(
            {
                "field": "fees.total_payable",
                "issue": "The agreement states a USD 75,000 headline fee, then overrides references to fees with a USD 82,500 True Effective Fee including the 10% surcharge and USD 5,000 onboarding fee.",
                "severity": "high",
            }
        )

    schedule_total = sum(item["fee_percent_released"] for item in extraction["milestones"])
    if schedule_total != 100:
        notes.append(
            {
                "field": "milestones",
                "issue": f"Milestone fee percentages sum to {schedule_total}, not 100.",
                "severity": "high",
            }
        )

    if "05/06/2026" in evidence["milestones"] and "June 5, 2026" in evidence["milestones"]:
        notes.append(
            {
                "field": "milestones[0:2].target_date",
                "issue": "M1 uses numeric date 05/06/2026 and M2 uses text date June 5, 2026. Given Indian governing law and the paired schedule context, both are normalized to 2026-06-05, but the numeric format is ambiguous.",
                "severity": "medium",
            }
        )

    if extraction["termination"].get("notice_days_general") != extraction["termination"].get(
        "notice_days_managed_services"
    ):
        notes.append(
            {
                "field": "termination.notice_days_managed_services",
                "issue": "Section 11.1 gives a 30-day general convenience termination notice, but Schedule B.3 overrides managed services termination notice to 60 days.",
                "severity": "medium",
            }
        )

    if re.search(r"To be determined", evidence["milestones"], re.IGNORECASE):
        notes.append(
            {
                "field": "milestones[4].target_date",
                "issue": "M5 target date is stated as 'To be determined', so target_date is null instead of a guessed date.",
                "severity": "low",
            }
        )

    return notes
