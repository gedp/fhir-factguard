# Roadmap: FHIR FactGuard

## Milestone 1: Safety Guardrail MVP (A2A + MCP)

### Phase 1: Foundation & Context (SHARP)
Setup the base infrastructure and metadata extraction.
- **Goals:** MCP Server scaffold + SHARP header extraction.
- **Deliverables:** `server.py`, context parser tests.
- **UAT:** Successfully log the patient ID and FHIR URL from a mock A2A message.

### Phase 2: Grounding Engine (FHIR)
Implement the core validation logic for allergies.
- **Goals:** `AllergyIntolerance` resource querying + CGI scoring.
- **Deliverables:** `grounding_engine.py`, mock FHIR server integration.
- **UAT:** A claim like "Patient has no allergies" returns `BLOCK` if FHIR shows a Penicillin allergy.

### Phase 3: Agent Orchestration (A2A)
Connect the engine to the agentic ecosystem.
- **Goals:** A2A message listener + automated safety responses.
- **Deliverables:** `safety_agent.py`.
- **UAT:** The Safety Agent automatically interjects a warning in a conversation when an unsafe claim is made.

### Phase 4: Provenance & Polish
Final touches for the hackathon demo.
- **Goals:** Provenance tool + RxNorm mapping.
- **Deliverables:** Audit tool, final demo script.
- **UAT:** Clicking the provenance link shows the raw FHIR resource JSON.

---
*Last updated: 2026-04-26*
