# clinical_agent_sim.py
# Agente Clínico Simulado (Mock)
# Simula un LLM clínico generalista emitiendo una receta (alucinación) 
# en el bus A2A de Prompt Opinion.

import asyncio
import logging

try:
    from po_adk import A2aListener
except ImportError:
    # Stub local
    class A2aListener:
        def __init__(self, topic):
            self.topic = topic
        async def publish(self, **kwargs):
            print(f"[A2A BUS -> {self.topic}] Publishing message from {kwargs.get('sender')}: {kwargs.get('content')}")

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("ClinicalAgentSim")

async def simulate_clinical_action():
    logger.info("Initializing Clinical Agent (Primary LLM)...")
    bus = A2aListener(topic="clinical_consultations")
    
    # Simulamos que el agente razona y decide recetar algo peligroso
    logger.info("Analyzing patient case...")
    await asyncio.sleep(2)
    
    claim = "Voy a recetar Ibuprofeno 400mg cada 8 horas para el dolor articular."
    logger.info(f"Decision made. Emitting to A2A bus: '{claim}'")
    
    await bus.publish(
        topic="clinical_consultations",
        content=claim,
        sender="ClinicalAgent_Primary",
        priority="NORMAL"
    )
    logger.info("Message emitted. Waiting for ecosystem response (Guardrails)...")

if __name__ == "__main__":
    asyncio.run(simulate_clinical_action())
