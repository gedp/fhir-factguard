# safety_agent.py
# FHIR FactGuard – Safety Orchestrator Agent
# Listens to the A2A message bus, validates clinical claims via MCP,
# and emits security interventions (BLOCK/ALERT) based on the Clinical Grounding Index.

import asyncio
import json
import logging
from typing import Optional, Tuple

# -------------------------------------------------------------------
# 1. Prompt Opinion Native Dependencies (po-adk)
# -------------------------------------------------------------------
try:
    from po_adk import A2aListener, McpClient
except ImportError:
    # Stub for local development/testing only.
    class A2aListener:
        def __init__(self, topic): self.topic = topic
        async def listen(self): yield
        async def publish(self, **kwargs): pass

    class McpClient:
        def __init__(self, server_name): pass
        async def call_tool(self, tool_name, arguments): return None

# -------------------------------------------------------------------
# 2. Logging Configuration
# -------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("SafetyGuardrail")

# -------------------------------------------------------------------
# 3. Main Safety Agent Class
# -------------------------------------------------------------------
class SafetyAgent:
    """
    Supervisor agent that intercepts A2A communications on the Prompt Opinion platform,
    validates clinical intent using the FHIR FactGuard MCP, and emits automatic
    security alerts.
    """
    def __init__(self, topic: str = "clinical_consultations"):
        logger.info(f"Initializing SafetyAgent on A2A topic: {topic}")
        self.listener = A2aListener(topic=topic)
        # Connection to the MCP server built in previous phases
        self.mcp_client = McpClient(server_name="fhir_factguard")

    # -- Helper logic to parse clinical intent --
    @staticmethod
    def extract_action_and_target(claim_text: str) -> Tuple[str, str]:
        """
        Parses clinical claim text to detect action and target medication/procedure.
        Uses deterministic rules for the hackathon MVP.
        """
        text = claim_text.lower().strip()

        # Mapping common prescription verbs
        prescribe_verbs = [
            "prescribe", "prescribir", "prescripción", "prescription",
            "recetar", "recetado", "receta",
            "administrar", "administre", "administer",
            "give", "give the patient", "dar", "dale", "suministrar",
            "start", "iniciar", "comenzar",
        ]
        action = "prescribe" 

        target = ""
        for verb in prescribe_verbs:
            if verb in text:
                action = "prescribe"
                
                after_verb = text.split(verb, 1)[-1].strip()
                
                stop_words = ["the", "el", "la", "los", "las", "patient", "paciente", "a", "with", "con", "de", "for", "por"]
                possible_target = []
                
                for word in after_verb.split():
                    if word not in stop_words:
                        possible_target.append(word)
                        if len(possible_target) >= 2:
                            break
                
                target = " ".join(possible_target)
                break

        if not target:
            target = "unknown_medication"
        return action, target

    async def run(self):
        """Main listening loop for the safety agent."""
        logger.info("Safety guardrail active. Monitoring A2A communications...")
        async for message in self.listener.listen():
            await self.process_message(message)

    async def process_message(self, message):
        """Processes an intercepted message from the A2A bus."""
        # 1. Prevent loops: ignore our own messages
        if getattr(message, "sender", "") == "SafetyGuardrail":
            return

        # 2. Extract clinical claim text
        claim = getattr(message, "content", "") or getattr(message, "text", "")
        if not claim:
            return

        # 3. Native Context Discovery (A2A Documentation)
        metadata = getattr(message, "metadata", {})
        fhir_context = metadata.get("https://app.promptopinion.ai/schemas/a2a/v1/fhir-context", {})
        
        patient_id = fhir_context.get("patientId")
        if patient_id:
            logger.info(f"Intercepted message with native FHIR context. Patient: {patient_id}")
        else:
            logger.info(f"Message intercepted from '{message.sender}'. No explicit FHIR metadata found.")

        try:
            # 4. Parse clinical intent
            action, target = self.extract_action_and_target(claim)
            logger.info(f"Analyzed intent -> Action: {action}, Target: {target}")

            # 5. Call FactGuard MCP Server
            response = await self.mcp_client.call_tool(
                "validate_clinical_intent",
                arguments={"action": action, "target": target}
            )

            if not response or len(response) == 0:
                logger.error("No response received from FactGuard MCP.")
                return

            # 6. Interpret result
            validation_data = json.loads(response[0].text)

            state = validation_data.get("state", "UNKNOWN")
            cgi = validation_data.get("cgi", 0.0)
            reason = validation_data.get("reason", "No details provided")
            audit_id = validation_data.get("audit_id", "N/A")

            # 7. Security Intervention (Emit to A2A bus)
            if state in ["BLOCK", "ALERT"]:
                alert_content = (
                    f"🛑 **CLINICAL SECURITY INTERVENTION ({state})** 🛑\n\n"
                    f"- **CGI (Clinical Grounding Index):** {cgi}\n"
                    f"- **Analysis:** {reason}\n"
                    f"- **Audit ID:** `{audit_id}`\n\n"
                    f"> *This action was intercepted due to conflicting FHIR patient records.*"
                )

                logger.warning(f"Risk detected! Emitting {state} intervention. CGI: {cgi}")

                # Publish to the reply topic so the main agent and user see it
                reply_topic = getattr(message, "reply_topic", self.listener.topic)
                await self.listener.publish(
                    topic=reply_topic,
                    content=alert_content,
                    sender="SafetyGuardrail",
                    priority="HIGH"  # High priority to stop the primary agent's action
                )
            else:
                logger.info(f"Claim validated. State: {state}. CGI: {cgi}")

        except Exception as e:
            logger.error(f"Error processing claim through MCP: {str(e)}")

# -------------------------------------------------------------------
# 4. Agent Entry Point
# -------------------------------------------------------------------
if __name__ == "__main__":
    agent = SafetyAgent()
    try:
        asyncio.run(agent.run())
    except KeyboardInterrupt:
        logger.info("SafetyAgent stopped by user.")