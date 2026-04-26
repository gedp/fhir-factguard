# FHIR FactGuard: Clinical Safety Orchestrator

## What This Is
FHIR FactGuard is a deterministic safety "Guardrail" designed to eliminate AI hallucinations in healthcare workflows. It acts as an autonomous overseer that validates clinical claims made by LLM-based agents against a patient's electronic health record (EHR) using the FHIR standard. 

The project leverages the **Prompt Opinion** ecosystem, specifically the **A2A (Agent-to-Agent)** protocol and the **SHARP (Secure Health Agentic Reference Protocol)** context propagation system.

## Core Value
- **Zero-Trust Safety:** Every clinical claim is treated as a hypothesis until verified against the patient's FHIR ground truth.
- **Seamless Interoperability:** Uses the SHARP protocol to automatically ingest patient context without clinician manual entry.
- **Proven Auditability:** Provides direct links (Provenance) to the FHIR resources that justify every safety decision.

## Context
AI agents in healthcare often make probabilistic claims (hallucinations) that can lead to adverse events. FHIR FactGuard bridges the gap between the creative but unreliable nature of LLMs and the deterministic, regulated nature of medical records.

## Requirements

### Validated
(None yet — ship to validate)

### Active
- [ ] **Phase 1: SHARP Context Extraction** — Automatically ingest `x-patient-id` and `x-fhir-server-url` from metadata headers.
- [ ] **Phase 2: FHIR Grounding Engine** — Implement tools to query `AllergyIntolerance` and `MedicationRequest` resources.
- [ ] **Phase 3: Clinical Grounding Index (CGI)** — Calculate a 0.0-1.0 score indicating the level of factual support for a claim.
- [ ] **Phase 4: A2A Safety Alerts** — Emit `BLOCK`, `ALERT`, or `VALID` notifications via the A2A protocol.

### Out of Scope
- **Direct EHR Writing:** The system is read-only to maintain strict security boundaries.
- **Non-FHIR Data Sources:** Only FHIR-compliant servers are supported in the initial version.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| **Python ADK** | Official Prompt Opinion support for FHIR and A2A; best-in-class health data libraries. | — Pending |
| **Two-Tool MCP** | Separates Intent (decision) from Provenance (audit), improving performance and UX. | — Pending |
| **RxNorm Normalization** | Essential for reliable drug-to-drug and drug-to-allergy checking. | — Pending |

## Evolution
This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-04-26 after initialization*
