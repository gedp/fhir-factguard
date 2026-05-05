# FHIR FactGuard - Clinical Zero-Trust Security 🛡️🩺

**FHIR FactGuard** is a Zero-Trust security layer built on top of the **Prompt Opinion** platform (ADK + MCP). It intercepts, audits, and validates clinical assertions and decisions made by general-purpose language models, cross-referencing them in real-time against the patient's FHIR history and standardized medical terminology (RxNorm).

## 🚀 The Problem
LLMs in clinical environments tend to hallucinate treatments or ignore the patient's complete medical history (e.g., allergies, contraindications). A clinical agent prescribing a dangerous medication (by failing to check the history) can have fatal consequences.

## 💡 The Solution
FactGuard acts as a "Guardrail" (Safety Orchestrator) that silently listens to the Agent-to-Agent (A2A) message bus. When it detects a clinical intent (e.g., prescribing a medication):
1. **Intercepts** the message on the A2A network.
2. **Normalizes** the medical term using the **RxNorm** API.
3. **Validates** against the patient's **FHIR** server to detect allergies and intolerances.
4. **Calculates a CGI (Clinical Grounding Index)**. If the CGI is low, it emits a **BLOCK** signal and stops the action, generating a stateless Base64 **Audit ID** for traceability.

## 🏗️ Architecture
The project consists of three main components:
* `server.py`: MCP Server exposing the `validate_clinical_intent` and `get_clinical_provenance` tools. It uses direct REST calls (httpx) ensuring zero heavy dependencies.
* `safety_agent.py`: Python orchestration agent using `po_adk.A2aListener`. It monitors the clinical consultations topic.
* `clinical_agent_sim.py`: Simulator for the demo that emits a risky medical prescription to trigger the system.

## 🛠️ Local Execution (Demo)
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start the MCP Server (Terminal 1)
python server.py

# 3. Start the Safety Agent (Terminal 2)
python safety_agent.py

# 4. Trigger the Simulated Agent (Terminal 3)
python clinical_agent_sim.py
```
