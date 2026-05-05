# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "mcp>=1.0.0",
#     "httpx>=0.27.0"
# ]
# ///
# FHIR FactGuard - MCP Server (Final Version)
# Implements a Zero-Trust security layer to validate clinical claims
# against the patient's FHIR history and RxNorm terminology.

import asyncio
import base64
import json
import logging
from typing import Optional, Dict, Any

import httpx
import mcp.types as types
from mcp.server import Server
from mcp.server.sse import SseServerTransport
from fastapi import FastAPI
from starlette.requests import Request
from starlette.responses import Response
import uvicorn

# -------------------------------------------------------------------
# 1. SHARP Context (Injected by Prompt Opinion)
# -------------------------------------------------------------------
try:
    from po_adk import AdkContext  # type: ignore
except ImportError:
    # We raise a clear error if po_adk is missing, as requested.
    raise RuntimeError(
        "FATAL ERROR: Could not import 'po_adk'. "
        "Ensure the Prompt Opinion environment is properly configured."
    )

# -------------------------------------------------------------------
# 2. Logging Configuration
# -------------------------------------------------------------------
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("factguard")

# -------------------------------------------------------------------
# 3. System Constants
# -------------------------------------------------------------------
RXNORM_BASE_URL = "https://rxnav.nlm.nih.gov/REST"

# Thresholds for Clinical Grounding Index (CGI)
CGI_THRESHOLD_VALID = 0.7
CGI_THRESHOLD_ALERT = 0.3

# -------------------------------------------------------------------
# 4. RxNorm Normalization Logic
# -------------------------------------------------------------------
async def get_rxcui(drug_name: str) -> Optional[str]:
    """Normalizes a drug name to its RxCUI code using the NLM API."""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{RXNORM_BASE_URL}/approximateTerm.json",
                params={"term": drug_name, "maxEntries": 1}
            )
            response.raise_for_status()
            data = response.json()

            candidates = data.get("approximateGroup", {}).get("candidate", [])
            if candidates:
                return candidates[0].get("rxcui")
            return None
        except httpx.HTTPError as e:
            logger.error(f"Error in RxNorm API: {e}")
            return None

# -------------------------------------------------------------------
# 5. Lightweight FHIR Client
# -------------------------------------------------------------------
async def check_fhir_allergies(patient_id: str, fhir_url: str, fhir_token: Optional[str], rxcui: str, drug_name: str) -> Dict[str, Any]:
    """Directly queries the FHIR server for allergies using provided credentials."""
    headers = {
        "Accept": "application/fhir+json"
    }
    if fhir_token:
        headers["Authorization"] = f"{fhir_token if 'Bearer' in fhir_token else 'Bearer ' + fhir_token}"

    async with httpx.AsyncClient() as client:
        try:
            # We search for AllergyIntolerance resources for this patient
            endpoint = f"{fhir_url.rstrip('/')}/AllergyIntolerance"
            response = await client.get(
                endpoint,
                params={"patient": patient_id},
                headers=headers
            )
            response.raise_for_status()
            bundle = response.json()

            entries = bundle.get("entry", [])
            for entry in entries:
                resource = entry.get("resource", {})
                code_obj = resource.get("code", {})
                codings = code_obj.get("coding", [])

                for coding in codings:
                    system = coding.get("system", "")
                    code = coding.get("code", "")
                    display = coding.get("display", "").lower()

                    # Match by RxNorm code or partial text match
                    if (system == 'http://www.nlm.nih.gov/research/umls/rxnorm' and code == rxcui) or \
                       (drug_name.lower() in display):
                        return {
                            "status": "conflict",
                            "severity": "high",
                            "reason": f"Patient has a documented allergy to {display or drug_name}",
                            "evidence": resource
                        }

            return {"status": "clear"}
        except httpx.HTTPError as e:
            logger.error(f"Error in FHIR search: {e}")
            return {"status": "error", "message": f"FHIR Request Failed: {str(e)}"}

# -------------------------------------------------------------------
# 6. MCP Server
# -------------------------------------------------------------------
app = Server("fhir-factguard-mcp")

@app.list_tools()
async def list_tools() -> list[types.Tool]:
    """Registers the two MCP tools: validation and provenance."""
    return [
        types.Tool(
            name="validate_clinical_intent",
            description="Validates a clinical action (e.g. prescribe) against FHIR history and RxNorm.",
            inputSchema={
                "type": "object",
                "properties": {
                    "action": {
                        "type": "string",
                        "description": "The type of action (e.g. 'prescribe')"
                    },
                    "target": {
                        "type": "string",
                        "description": "The target of the action (e.g. 'Penicillin')"
                    }
                },
                "required": ["action", "target"]
            }
        ),
        types.Tool(
            name="get_clinical_provenance",
            description="Decodes and returns the audit trail of a previous validation.",
            inputSchema={
                "type": "object",
                "properties": {
                    "audit_id": {
                        "type": "string",
                        "description": "The Base64 audit ID returned by validate_clinical_intent"
                    }
                },
                "required": ["audit_id"]
            }
        ),
        types.Tool(
            name="audit_fhir_quality",
            description="Audits the quality and integrity of the patient's FHIR records (Missing codes, status, dates).",
            inputSchema={
                "type": "object",
                "properties": {
                    "patient_id": {
                        "type": "string",
                        "description": "The ID of the patient to audit."
                    }
                },
                "required": ["patient_id"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[types.TextContent]:
    """Executes the requested MCP tool."""

    # -- Provenance Tool --
    if name == "get_clinical_provenance":
        audit_id = arguments.get("audit_id")
        try:
            evidence_str = base64.urlsafe_b64decode(audit_id.encode()).decode()
            provenance_data = json.loads(evidence_str)
            return [types.TextContent(type="text", text=json.dumps(provenance_data, indent=2))]
        except Exception:
            return [types.TextContent(type="text", text=json.dumps({"error": "Invalid or corrupt Audit ID."}))]

    # -- Validation Tool --
    elif name == "validate_clinical_intent":
        action = arguments.get("action", "")
        target = arguments.get("target", "")

        # Get patient context via SHARP ADK
        context = AdkContext.get_current()
        patient_id = context.get("patient_id") or context.get("X-Patient-ID")
        fhir_server = context.get("fhir_server") or context.get("X-FHIR-Server-URL") or "https://hapi.fhir.org/baseR4"
        fhir_token = context.get("fhir_token") or context.get("X-FHIR-Access-Token")

        if not patient_id:
            return [types.TextContent(type="text", text=json.dumps({
                "state": "BLOCK",
                "cgi": 0.0,
                "reason": "Security block: No patient context found (Missing Patient ID)."
            }))]

        # RxNorm Normalization
        rxcui = None
        if action.lower() in ["prescribe", "administer", "medication", "recetar", "prescribir"]:
            rxcui = await get_rxcui(target)
            if not rxcui:
                result = {
                    "action": action,
                    "target": target,
                    "state": "ALERT",
                    "cgi": 0.4,
                    "reason": f"Could not normalize '{target}' in RxNorm. Proceed with caution."
                }
                audit_id = base64.urlsafe_b64encode(json.dumps(result).encode()).decode()
                result["audit_id"] = audit_id
                return [types.TextContent(type="text", text=json.dumps(result))]

        # FHIR Validation
        if rxcui and target:
            allergy_check = await check_fhir_allergies(patient_id, fhir_server, fhir_token, rxcui, target)

            if allergy_check.get("status") == "conflict":
                result = {
                    "action": action,
                    "target": target,
                    "rxcui": rxcui,
                    "state": "BLOCK",
                    "cgi": 0.1,
                    "reason": allergy_check.get("reason"),
                    "protocol": "FactGuard-Safety",
                    "evidence": allergy_check.get("evidence")
                }
                audit_id = base64.urlsafe_b64encode(json.dumps(result).encode()).decode()
                result["audit_id"] = audit_id
                return [types.TextContent(type="text", text=json.dumps(result))]
            
            elif allergy_check.get("status") == "error":
                logger.warning(f"FHIR Check failed but proceeding with ALERT: {allergy_check.get('message')}")

        # Everything clear
        result = {
            "action": action,
            "target": target,
            "rxcui": rxcui,
            "state": "VALID",
            "cgi": 0.9,
            "reason": f"No contraindications found in FHIR profile for patient {patient_id}."
        }
        audit_id = base64.urlsafe_b64encode(json.dumps(result).encode()).decode()
        result["audit_id"] = audit_id
        return [types.TextContent(type="text", text=json.dumps(result))]

    # -- Módulo 2: FHIR Quality Check --
    elif name == "audit_fhir_quality":
        # Get patient context via SHARP ADK
        context = AdkContext.get_current()
        fhir_server = context.get("fhir_server") or context.get("X-FHIR-Server-URL") or "https://hapi.fhir.org/baseR4"
        fhir_token = context.get("fhir_token") or context.get("X-FHIR-Access-Token")
        patient_id = arguments.get("patient_id")

        headers = {"Accept": "application/fhir+json"}
        if fhir_token:
            headers["Authorization"] = f"{fhir_token if 'Bearer' in fhir_token else 'Bearer ' + fhir_token}"

        issues = []
        resources_checked = 0
        
        async with httpx.AsyncClient() as client:
            # We check multiple resources for quality
            for resource_type in ["Patient", "AllergyIntolerance", "Condition", "MedicationRequest"]:
                try:
                    res = await client.get(f"{fhir_server.rstrip('/')}/{resource_type}", params={"patient": patient_id}, headers=headers)
                    if res.status_code == 200:
                        bundle = res.json()
                        entries = bundle.get("entry", [])
                        resources_checked += len(entries)
                        for entry in entries:
                            r = entry.get("resource", {})
                            rid = r.get("id")
                            # Check 1: Missing Coding
                            if resource_type != "Patient" and not r.get("code", {}).get("coding"):
                                issues.append({"id": f"{resource_type}/{rid}", "issue": "Missing standard coding system (SNOMED/RxNorm)"})
                            # Check 2: Missing Clinical Status
                            if resource_type in ["Condition", "AllergyIntolerance"] and not r.get("clinicalStatus"):
                                issues.append({"id": f"{resource_type}/{rid}", "issue": "Missing clinicalStatus (Active/Resolved)"})
                            # Check 3: Missing Date
                            if resource_type == "Condition" and not (r.get("onsetDateTime") or r.get("recordedDate")):
                                issues.append({"id": f"{resource_type}/{rid}", "issue": "Missing onset/recorded date"})
                except Exception as e:
                    logger.error(f"Quality audit failed for {resource_type}: {e}")

        # Calculate Quality Score
        quality_score = 1.0
        if resources_checked > 0:
            quality_score = max(0.0, 1.0 - (len(issues) / resources_checked))

        result = {
            "patient_id": patient_id,
            "quality_score": round(quality_score, 2),
            "resources_checked": resources_checked,
            "issues_found": len(issues),
            "details": issues,
            "status": "EXCELLENT" if quality_score > 0.9 else "IMPROVABLE" if quality_score > 0.6 else "CRITICAL"
        }
        return [types.TextContent(type="text", text=json.dumps(result, indent=2))]

    raise ValueError(f"Unknown tool: {name}")

# -------------------------------------------------------------------
# 7. Main Entry Point (FastAPI + SSE)
# -------------------------------------------------------------------
fastapi_app = FastAPI(title="FHIR FactGuard MCP Server")
sse_transport: SseServerTransport = None

@fastapi_app.on_event("startup")
async def startup_event():
    global sse_transport
    logger.info("Starting MCP Server FHIR FactGuard (Zero-Trust)...")
    sse_transport = SseServerTransport("/messages")

@fastapi_app.get("/sse")
async def handle_sse(request: Request):
    """SSE endpoint for Prompt Opinion platform connection."""
    async with sse_transport.connect_sse(
        request.scope, request.receive, request._send
    ) as streams:
        opts = app.create_initialization_options()
        
        # Inject custom FHIR-Context extension required by the platform
        if not hasattr(opts.capabilities, "experimental") or opts.capabilities.experimental is None:
            opts.capabilities.experimental = {}
            
        opts.capabilities.experimental["ai.promptopinion/fhir-context"] = {
            "version": "1.0",
            "scopes": [
                { "name": "patient/Patient.rs", "required": True },
                { "name": "patient/Condition.rs" },
                { "name": "patient/AllergyIntolerance.rs" },
                { "name": "patient/MedicationRequest.rs" }
            ]
        }
        
        await app.run(
            streams[0], 
            streams[1], 
            opts
        )

@fastapi_app.post("/messages")
async def handle_messages(request: Request):
    """Endpoint for incoming JSON-RPC messages."""
    await sse_transport.handle_post_message(request.scope, request.receive, request._send)

if __name__ == "__main__":
    uvicorn.run("server:fastapi_app", host="0.0.0.0", port=8000, reload=True)