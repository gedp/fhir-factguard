# FHIR FactGuard - Clinical Zero-Trust Security 🛡️🩺

**FHIR FactGuard** es una capa de seguridad Zero-Trust construida sobre la plataforma **Prompt Opinion** (ADK + MCP). Intercepta, audita y valida afirmaciones y decisiones clínicas emitidas por modelos de lenguaje generales, cruzándolas en tiempo real contra el historial FHIR del paciente y terminología médica estandarizada (RxNorm).

## 🚀 El Problema
Los LLMs en entornos clínicos tienden a alucinar tratamientos o ignorar el historial completo del paciente (ej. alergias, contraindicaciones). Un agente clínico que receta una medicación peligrosa (por no ver el historial) puede tener consecuencias fatales.

## 💡 La Solución
FactGuard actúa como un "Guardarraíl" (Safety Orchestrator) que escucha silenciosamente el bus de mensajes Agent-to-Agent (A2A). Cuando detecta una intención clínica (ej. prescribir un medicamento):
1. **Intercepta** el mensaje en la red A2A.
2. **Normaliza** el término médico usando la API de **RxNorm**.
3. **Valida** contra el servidor **FHIR** del paciente para detectar alergias e intolerancias.
4. **Calcula un CGI (Clinical Grounding Index)**. Si es bajo, emite una señal de **BLOCK** y detiene la acción, generando un **Audit ID** en Base64 sin estado para trazabilidad.

## 🏗️ Arquitectura
El proyecto consta de tres componentes principales:
* `server.py`: Servidor MCP que expone las herramientas `validate_clinical_intent` y `get_clinical_provenance`. Usa llamadas REST directas (httpx) asegurando cero dependencias pesadas.
* `safety_agent2.py`: Agente de orquestación en Python usando `po_adk.A2aListener`. Monitorea el tópico de consultas clínicas.
* `clinical_agent_sim.py`: Simulador para la demo que emite una receta médica riesgosa para activar el sistema.

## 🛠️ Ejecución Local (Demo)
```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Levantar el Servidor MCP (Terminal 1)
python server.py

# 3. Levantar el Agente de Seguridad (Terminal 2)
python safety_agent2.py

# 4. Disparar el Agente Simulado (Terminal 3)
python clinical_agent_sim.py
```
