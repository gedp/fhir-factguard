# Phase 1 Research: SHARP & A2A Integration

## SHARP Protocol Specifications
The context is transmitted via HTTP headers and A2A metadata.

### Standard Headers
- `x-fhir-server-url`: Base URL of the FHIR server.
- `x-fhir-access-token`: Bearer token for server auth.
- `x-patient-id`: Unique patient ID.

### A2A Extension Metadata
Stored under `fhir-context`:
- `fhirUrl`
- `fhirToken`
- `patientId`

## po-adk-python Integration
The library uses a pre-run hook to parse metadata into the tool context.

### Extraction Code
```python
# Values are available in tool_context.state
fhir_url = tool_context.state.get("fhir_url")
patient_id = tool_context.state.get("patient_id")
```

## MCP Infrastructure
- **Server:** Python-based using the `mcp` library.
- **Tools:**
    1. `validate_clinical_intent`: Claims -> Status (VALID/BLOCK/ALERT) + CGI score.
    2. `get_clinical_provenance`: Audit logs for grounding verification.

## Dependencies
- `mcp`
- `po-adk-python` (version matching hackathon guidelines)
- `fhirpy` or `requests` for FHIR interaction.
- `python-dotenv` for local testing.
