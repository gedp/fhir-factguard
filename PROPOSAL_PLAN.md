# Plan Maestro de Arquitectura: FHIR-Grounding Validator
**Proyecto para el Hackathon:** Agents Assemble - Healthcare AI Endgame
**Liderazgo Técnico:** Antigravity (AI Coding Assistant)
**Estado:** Fase de Diseño Final

---

## 1. Diagnóstico y Propuesta de Valor (El "Por qué")

### 1.1 El Problema de la Alucinación Clínica
En el entorno de salud, los modelos de lenguaje (LLMs) presentan un riesgo crítico: la **alucinación clínica**. Un agente puede sugerir un tratamiento basado en conocimiento general médico que contradice el historial específico de un paciente (ej. recetar un fármaco que interactúa con una condición existente o una alergia documentada).

### 1.2 La Propuesta: "Grounding" Determinista
Este proyecto no busca mejorar el razonamiento del LLM, sino implementar un **sistema de validación determinista**. El sistema actúa como una capa de "Ground Truth" que cruza cada afirmación clínica contra los recursos FHIR (Fast Healthcare Interoperability Resources) del paciente en tiempo real.

---

## 2. Estrategia de Impacto en el Hackathon

Para destacar en **Agents Assemble**, este plan se enfoca en tres pilares que los jueces (especialmente Josh Mandel) valoran:
1.  **Interoperabilidad Semántica:** Uso nativo de FHIR en lugar de texto plano.
2.  **Context Awareness (SHARP):** Uso del protocolo de propagación de contexto para que el agente sea "consciente" del paciente sin que el usuario tenga que proveer datos manualmente.
3.  **Ecosistema A2A (Agent-to-Agent):** El validador no es una aplicación aislada; es un **Safety Agent** que puede observar y proteger cualquier otra conversación en la plataforma.

---

## 3. Arquitectura del Sistema (Deep Dive)

El sistema se divide en dos componentes técnicos integrados:

### 3.1 Componente A: Motor de Validación (Servidor MCP)
Servidor basado en el **Model Context Protocol** que expone herramientas de inspección clínica.

- **Herramienta: `validate_clinical_intent`**
  - **Inputs:** `clinical_claim` (string), `patient_context` (metadata).
  - **Lógica Interna:**
    1. Extrae entidades (Medicamentos, Alergias, Diagnósticos).
    2. Consulta el servidor FHIR vía SHARP.
    3. Compara: `Claim -> Entity -> FHIR Observation/Allergy`.
- **Herramienta: `get_clinical_provenance`**
  - Retorna los enlaces JSON originales del recurso FHIR que respaldan o refutan la afirmación para auditoría humana.

### 3.2 Componente B: Safety Orchestrator (Agente A2A)
Un agente construido con el **Prompt Opinion ADK (Python)** que orquestra la seguridad.

- **Flujo de Intercepción:**
  1. El agente escucha un mensaje del "Agente Primario" (ej. un asistente de consulta).
  2. Extrae los headers de contexto SHARP (`x-fhir-server-url`, `x-patient-id`).
  3. Llama al Servidor MCP para validar el contenido.
  4. Si el **CGI (Clinical Grounding Index)** es bajo, emite un mensaje de alerta **A2A** con prioridad alta.

---

## 4. Protocolos y Estándares (Especificaciones)

### 4.1 SHARP (Secure Health Agentic Reference Protocol)
El agente implementará hooks para capturar automáticamente el contexto de seguridad inyectado por la plataforma:
- `x-fhir-server-url`: Endpoint del servidor EHR (ej. Darena Health).
- `x-fhir-access-token`: Token de acceso dinámico (OAuth2).
- `x-patient-id`: El ID único del paciente en sesión.

### 4.2 COIN (Conversational Interoperability)
Implementación de respuestas estructuradas para que el validador pueda "conversar" con otros agentes. No es solo un log de errores; es un diálogo técnico que previene la ejecución de acciones inseguras.

---

## 5. Métrica de Éxito: Clinical Grounding Index (CGI)

Inspirado en el índice **EPI (Executive Performance Index)**, desarrollaremos el **CGI**:
- **CGI 1.0 (Validado):** Existe evidencia directa en FHIR que respalda la afirmación.
- **CGI 0.5 (Inconcluso):** No hay datos suficientes en FHIR para validar ni refutar (Alerta de precaución).
- **CGI 0.0 (Contradicción):** Existe evidencia en FHIR que contradice directamente la afirmación (Bloqueo de seguridad).

---

## 6. Hoja de Ruta de Implementación (Roadmap)

### Fase 1: Infrastructura Core (MCP)
- Setup de servidor Python MCP.
- Implementación de clientes FHIR (AllergyIntolerance, MedicationRequest).
- Validación de conectividad con Sandbox de Darena Health.

### Fase 2: Lógica de Validación (Grounding)
- Desarrollo de algoritmos de matching semántico entre texto de LLM y códigos (RxNorm, SNOMED CT).
- Implementación de la herramienta de comparación de seguridad.

### Fase 3: Orquestación A2A (The Guardrail)
- Desarrollo del Agente Supervisor usando `po-adk-python`.
- Configuración de suscripciones A2A para monitoreo pasivo.

### Fase 4: Reporte y Provenance
- Generación de reportes de seguridad en formato Markdown para el clínico.
- Pruebas de estrés con alucinaciones inducidas para validar la tasa de detección.

---

## 7. Conclusión: Por qué este proyecto puede ganar
Porque no es un "chatterbot" más. Es una pieza de **infraestructura de seguridad crítica**. En un ecosistema de agentes médicos, el agente más valioso no es el que más habla, sino el que asegura que nada de lo que se diga ponga en riesgo al paciente. Este enfoque en la **seguridad determinista basada en estándares (FHIR)** es el estándar de oro que busca la industria.
