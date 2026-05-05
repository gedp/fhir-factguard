# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "mcp>=1.0.0",
#     "httpx>=0.27.0"
# ]
# ///

import asyncio
import logging
from server import get_rxcui, check_fhir_allergies

# Setup basic logging for the test
logging.basicConfig(level=logging.INFO)

async def run_tests():
    print("--- Testing RxNorm API ---")
    drug = "penicillin"
    print(f"Normalizing '{drug}'...")
    rxcui = await get_rxcui(drug)
    print(f"RxCUI for '{drug}': {rxcui}")
    
    if not rxcui:
        print("Failed to get RxCUI. The RxNorm API might be down or drug not found.")
        return

    print("\n--- Testing FHIR Integration ---")
    # Using public HAPI FHIR server
    fhir_server = "https://hapi.fhir.org/baseR4"
    
    # We don't have a guaranteed patient ID with an allergy, so we'll test with a fake one to ensure the connection works,
    # or we can try to search for an existing patient with an AllergyIntolerance to penicillin on the public server.
    # For now, let's test the connection with a random ID.
    test_patient_id = "example"
    print(f"Checking FHIR server {fhir_server} for patient '{test_patient_id}'...")
    
    result = await check_fhir_allergies(test_patient_id, fhir_server, rxcui, drug)
    print(f"Result: {result}")

if __name__ == "__main__":
    asyncio.run(run_tests())
