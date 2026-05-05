# Phase 1 Plan: Foundation & Context (SHARP)

This phase establishes the core communication layer between the Prompt Opinion platform and our safety orchestrator.

## Tasks

### T1: Project Initialization
- [ ] Create `requirements.txt` with `mcp`, `po-adk-python`, `fhirpy`, `python-dotenv`.
- [ ] Create a virtual environment `.venv`.
- [ ] Create a `.env.example` file with placeholders for FHIR credentials.

### T2: MCP Server Skeleton
- [ ] Create `server.py` using the `mcp` Python SDK.
- [ ] Define the basic server metadata (name: "FHIR FactGuard").
- [ ] Implement the `po-adk-python` hook registration for context extraction.

### T3: Context Extraction Logic
- [ ] Implement a utility class `ContextManager` to handle `tool_context.state` mapping.
- [ ] Create a `debug_context` tool to print the extracted `patient_id` and `fhir_url` to verify SHARP headers are working.

### T4: Tool Schema Definitions
- [ ] Define the `validate_clinical_intent` tool signature:
    - Input: `claim` (string), `category` (enum: MEDICATION, ALLERGY, CONDITION).
    - Output: `cgi_score` (float), `status` (BLOCK/ALERT/VALID), `message` (string).
- [ ] Define the `get_clinical_provenance` tool signature:
    - Input: `request_id` (optional).
    - Output: List of grounding sources found in FHIR.

## Verification
- [ ] Run `python server.py` and verify it starts.
- [ ] Use a test script to call `debug_context` with mocked SHARP headers.
