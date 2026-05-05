# Phase 1 Context: Foundation & Context (SHARP)

## Goal
Establish the foundational infrastructure for FHIR FactGuard, focusing on the **SHARP** (Secure Health Agentic Reference Protocol) context bridge and the basic **MCP** (Model Context Protocol) server structure.

## Context
FHIR FactGuard acts as a safety layer between a clinical agent and medical data. To perform its job, it must know *which* patient and *which* FHIR server it is auditing. The SHARP protocol provides this context through standardized headers/metadata in the A2A (Agent-to-Agent) communication.

## Objectives
- Initialize the Python-based MCP server.
- Implement the SHARP metadata extraction logic.
- Define the core tool schemas for `validate_clinical_intent` and `get_clinical_provenance`.
- Ensure environment compatibility with `po-adk-python`.

## Success Criteria
- [ ] Python environment is set up with required dependencies.
- [ ] MCP server starts successfully.
- [ ] A test script can simulate a SHARP-compliant request and the server extracts `patient_id` and `fhir_url` correctly.
