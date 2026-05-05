# Demo Script - Hackathon (3 Minutes)

**Prerequisites:**
1. Have 3 terminal windows (or VSCode split terminals) ready in the project directory.
2. Load the `patient_bundle.json` into the Prompt Opinion FHIR Sandbox to populate Carlos Martinez's clinical history (Penicillin allergy, Hypertension, Diabetes).

---

### ⏱️ 0:00 - 0:45 | The Problem and the Solution (Pitch)
**[Speak to the camera / Show Architecture]**
* "Hello, we are the team behind **FHIR FactGuard**."
* "LLMs applied to medicine suffer from two major problems: hallucinations and lack of context. If a primary Clinical Agent prescribes penicillin to an allergic patient because it ignored the medical record, the result can be fatal."
* "That's why we built FactGuard: a Zero-Trust security guardrail. We use the **Agent-to-Agent (A2A)** and **MCP** architecture from Prompt Opinion to intercept and validate medical decisions in real-time against the patient's actual FHIR records."

### ⏱️ 0:45 - 1:30 | The Code: FactGuard MCP
**[Show the `server.py` file]**
* "We built an ultra-lightweight MCP server. We eliminated heavy libraries like `fhirpy` and connected directly via HTTP requests to the FHIR server injected by SHARP."
* "When our Safety Agent queries this MCP, the tool intercepts the medical intent, normalizes it through **RxNorm**, and looks for dangerous overlaps (like allergies) in FHIR."
* "A vital technical detail: traceability. Our MCP is completely _stateless_. We encode all validation evidence in Base64 within the `audit_id`. The MCP scales infinitely."

### ⏱️ 1:30 - 2:30 | The Demo (Live Execution)
**[Terminal Action]**
1. **(Terminal 1)**: "First, we start our MCP server: `python server.py`. The server is now available to the ecosystem."
2. **(Terminal 2)**: "Second, we activate our supervisor: `python safety_agent.py`. This A2A agent silently subscribes to the clinical channel and begins auditing."
3. **(Terminal 3)**: "Third, we trigger a generic Clinical Agent on the platform: `python clinical_agent_sim.py`."
   * _[On screen, Terminal 3 is shown emitting the prescription for Penicillin]_
   * "The primary agent has made a decision and emits the prescription for Penicillin."
   * _[On screen, Terminal 2 detects it, calls the MCP, and prints a red BLOCK]_
   * "Look at Terminal 2! Our Safety Agent intercepted the message in milliseconds, extracted the intent, queried the FactGuard MCP, identified that the patient has a severe FHIR contraindication (Penicillin Allergy), and just emitted a **BLOCK** along with a low **Clinical Grounding Index (CGI)**, stopping the catastrophe."

### ⏱️ 2:30 - 3:00 | Conclusion
**[Speak to the camera]**
* "With FHIR FactGuard, we demonstrate that the future of clinical AI isn't blindly trusting a super model, but having multiple specialist agents auditing and restricting outputs using real standards (FHIR, RxNorm) and the MCP protocol."
* "Thanks to Prompt Opinion, clinical AI is now traceable, auditable, and safe. Thank you!"
