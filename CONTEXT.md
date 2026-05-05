# 🧠 Session Context: FHIR FactGuard Project State

> **Date:** 2026-04-26
> **Project:** FHIR FactGuard (Prompt Opinion Hackathon)
> **Goal:** Zero-Trust clinical safety layer using MCP and A2A.

## 🚀 Current Project Status: READY FOR DEMO
All planned modules are integrated, tested locally, and prepared for deployment to the Azure VM.

## 🛠️ Technical Stack & Integration
1.  **MCP Server (`server.py`)**:
    -   **Protocol**: MCP v1.0 over SSE (Server-Sent Events) via FastAPI.
    -   **Auth/Context**: Ingests SMART on FHIR tokens and Patient ID via `po_adk` (SHARP protocol).
    -   **Medical Logic**: 
        -   **RxNorm**: Normalizes drug names to RxCUI using the NLM public API (Free/No Key).
        -   **FHIR Validation**: Queries `AllergyIntolerance` to find clinical conflicts.
    -   **Módulo 2 (EHR Audit)**: Built-in `audit_fhir_quality` tool to evaluate record integrity.
2.  **Safety Agent (`safety_agent.py`)**:
    -   **A2A Orchestrator**: Subscribes to `clinical_consultations`.
    -   **Logic**: Intercepts prescriptions, calls the MCP, and emits **BLOCK** or **ALERT** messages back to the bus if risk is detected (CGI < 0.3).

## 📊 Demo Configuration (The "Happy Path")
-   **Patient**: Carlos Martinez (from `patient_bundle.json`).
-   **Clinical Fact**: He has a **Confirmed & Active Penicillin Allergy** (SNOMED: 91936005).
-   **The Trigger**: A primary agent prescribing "Penicillin".
-   **The Result**: FactGuard emits a `BLOCK` intervention in milliseconds.

## 🌐 Deployment Plan
-   **Host**: Azure VM.
-   **Domain**: `fhir.synergya.tech`.
-   **Port**: 8000 (Local) -> 443 (Nginx Reverse Proxy).
-   **Platform Registry**: Register the MCP tool in Prompt Opinion as `https://fhir.synergya.tech/sse`.

## 🧪 Testing & Evaluation
-   **Unit Tests**: `test_server.py` verifies RxNorm and FHIR connectivity.
-   **Simulator**: `clinical_agent_sim.py` simulates the "hallucinating" primary agent.
-   **Evaluation Harness**: Used for internal validation of multiple clinical scenarios before the live pitch.

---
**Next Actions for User:**
1. Upload code to Azure VM.
2. Configure Nginx for `fhir.synergya.tech`.
3. Run `nohup uvicorn server:fastapi_app --host 0.0.0.0 --port 8000 &`.
4. Register on the Prompt Opinion platform.
