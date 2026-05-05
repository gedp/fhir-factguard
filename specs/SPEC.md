# Technical Specification: FHIR FactGuard

## 1. Overview
**FHIR FactGuard** is a clinical safety orchestrator designed to operate as a deterministic guardrail within the Prompt Opinion ecosystem. Its primary mission is to validate clinical claims made by AI agents against a patient's FHIR-based Electronic Health Record (EHR) to prevent medical errors and hallucinations.

## 2. Architecture & Data Flow
The system acts as an intermediary layer between an AI agent and medical data sources.

1.  **Ingestion**: Receives A2A messages containing clinical intent.
2.  **Context Extraction**: Uses the **SHARP** protocol to extract `patient_id` and `fhir_server_url` from metadata.
3.  **Grounding**: Queries the FHIR server for relevant resources (Allergies, Medications, Conditions).
4.  **Verification**: Normalizes clinical terms using **RxNorm** and calculates the **Clinical Grounding Index (CGI)**.
5.  **Response**: Returns a safety status (`VALID`, `ALERT`, `BLOCK`) and the audit trail (Provenance).

## 3. Protocol Implementation

### 3.1 SHARP (Secure Health Agentic Reference Protocol)
FactGuard is SHARP-compliant, meaning it automatically propagates and ingests patient context via standardized headers and metadata.

**Expected SHARP Metadata:**
- `fhirUrl`: The base endpoint of the FHIR server.
- `fhirToken`: The authorization bearer token.
- `patientId`: The resource ID of the patient in focus.

### 3.2 COIN (Conversational Interoperability)
The system uses the COIN framework for Agent-to-Agent (A2A) communication, ensuring that safety decisions are transmitted in a format that other agents can programmatically consume.

## 4. MCP Interface (Tools)

### 4.1 `validate_clinical_intent`
The primary decision-making tool.
- **Inputs**:
    - `claim` (string): The clinical assertion to validate (e.g., "Prescribe Ibuprofen").
    - `category` (enum): `MEDICATION`, `ALLERGY`, `CONDITION`.
- **Logic**: Compares the claim against the patient's FHIR record.
- **Output**:
    - `cgi_score` (float): Numeric score from 0.0 to 1.0.
    - `status` (enum): `VALID` (score >= 0.8), `ALERT` (0.4 <= score < 0.8), `BLOCK` (score < 0.4).
    - `message` (string): Explanation of the decision.

### 4.2 `get_clinical_provenance`
The audit and transparency tool.
- **Inputs**:
    - `validation_id` (string): The ID of a previous validation request.
- **Output**:
    - `resources`: A list of FHIR Resource IDs and snippets (e.g., `AllergyIntolerance/123`) that served as evidence.

## 5. Metrics: Clinical Grounding Index (CGI)
CGI is a numeric representation of factual fidelity.

| Score | Meaning | Status Mapping |
|-------|---------|----------------|
| **1.0** | Explicit support in FHIR record. | `VALID` |
| **0.5** | Potential conflict or missing direct evidence. | `ALERT` |
| **0.0** | Direct contradiction (e.g., known allergy). | `BLOCK` |

## 6. Clinical Standards
- **Terminology**: Uses **RxNorm** for medication normalization and cross-checking.
- **Resources**: Initially supports `AllergyIntolerance`, `MedicationRequest`, and `Condition`.

---
*Document Version: 1.0.0*
*Last Updated: 2026-04-26*
