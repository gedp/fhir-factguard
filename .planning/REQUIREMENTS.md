# Requirements: FHIR FactGuard

## Must-Haves
- [ ] **MH-1: SHARP Protocol Compliance** — Successfully parse `x-fhir-server-url` and `x-patient-id` from A2A message metadata.
- [ ] **MH-2: MCP Server Infrastructure** — Expose `validate_clinical_intent` and `get_clinical_provenance` tools via MCP.
- [ ] **MH-3: FHIR Allergy Check** — Query `AllergyIntolerance` and compare against `clinical_claim`.
- [ ] **MH-4: CGI Calculation** — Return a numeric 0.0-1.0 score and a status (`BLOCK`/`ALERT`/`VALID`).
- [ ] **MH-5: Provenance Links** — Return the resource ID and type for the evidence found.

## Should-Haves
- [ ] **SH-1: RxNorm Normalization** — Map common drug names to RxNorm codes for better matching.
- [ ] **SH-2: MedicationRequest Sync** — Check if a drug is already prescribed or if there's a duplication.
- [ ] **SH-3: Multi-Agent Monitoring** — Ability to listen to all agents in a specific workstream.

## Could-Haves
- [ ] **CH-1: Observation Grounding** — Validate claims against lab results (e.g., "Patient is diabetic" vs `Observation` for HbA1c).
- [ ] **CH-2: UI Safety Dashboard** — A small React interface for real-time safety monitoring.

## Won't-Haves (For Now)
- **WH-1: EHR Write-back** — No modification of patient records.
- **WH-2: Telemedicine Integration** — Focus is purely on the agentic layer.

---
*Last updated: 2026-04-26*
