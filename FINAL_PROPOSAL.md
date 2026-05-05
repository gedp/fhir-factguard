# FHIR FactGuard: The Zero-Trust Clinical Safety Orchestrator

## 1. Executive Summary
FHIR FactGuard is a deterministic safety layer designed for the Prompt Opinion ecosystem. It intercepts clinical claims from AI agents and validates them against the patient's FHIR-based Electronic Health Record (EHR) in real-time. By calculating a **Clinical Grounding Index (CGI)**, it ensures that every medical suggestion is backed by clinical data, effectively eliminating AI hallucinations in high-stakes healthcare workflows.

## 2. The Problem: The "Hallucination Gap"
Generative AI is probabilistic. Healthcare is deterministic. When a clinical agent suggests a medication or a diagnosis, there is a "Hallucination Gap" where the AI might invent data or ignore critical patient allergies. Existing solutions are either generic chatbots or rigid form-based systems. FactGuard bridges this gap using an autonomous, interoperable guardrail.

## 3. Technical Innovation: Two-Tool Audit Architecture
Unlike simple validators, FactGuard implements a dual-tool MCP interface:

*   **`validate_clinical_intent`**: The decision engine. Normalizes claims via **RxNorm** (NLM API) and compares them against FHIR records to return a CGI score and status (**BLOCK / ALERT / VALID**).
*   **`get_clinical_provenance`**: The transparency engine. Provides the clinician with direct links to the FHIR resources (e.g., `AllergyIntolerance/123`) that justified the safety decision.

## 4. Interoperability: SHARP & COIN at the Core
FactGuard isn't just an app; it's a protocol-native citizen:
*   **SHARP Compliance**: Automatically ingests patient context (`x-patient-id`, `x-fhir-server-url`) from platform headers. Zero manual entry.
*   **COIN Integration**: Communicates safety alerts via A2A (Agent-to-Agent) metadata, allowing other agents in the workflow to adapt their behavior based on FactGuard's score.

## 5. The "Wow" Factor: The 3-Minute Demo Script
**Scenario**: An AI Medical Assistant suggests "Ibuprofen 400mg" for a patient's headache.
1.  **The Hallucination**: The LLM forgets the patient has a documented NSAID allergy in the FHIR record.
2.  **The Interception**: FactGuard's A2A Orchestrator detects the "medication intent".
3.  **The Validation**: FactGuard queries the FHIR server, finds the `AllergyIntolerance` resource, and calculates a **CGI of 0.0**.
4.  **The Magic Moment**: The platform displays a **CRITICAL BLOCK** alert. FactGuard provides the provenance: "Blocked: Patient has a severe allergy to NSAIDs (Resource ID: fhir-123)."

## 6. Future Roadmap: Module 2 (Pre-EHR Quality Check)
Beyond medication validation, FactGuard will evolve to audit complex diagnostics using **SNOMED CT** and lab observations, ensuring data integrity before it enters the EHR.

---
*Developed for the Agents Assemble Hackathon 2026*
