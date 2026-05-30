import functions_framework
from google.cloud import secretmanager
import json
import requests  # Or your broker's specific SDK
from neo_api_client import NeoAPI
from dotenv import load_dotenv
import os

load_dotenv()  # Load environment variables from .env file

# TODO: Replace with your actual GCP Project ID and Secret ID
PROJECT_ID = "795383211266"
SECRET_ID = "NEO_CREDENTIALS"

def update_gcp_secret(payload: str):
    """Updates the Secret Manager secret with the new credentials."""
    client = secretmanager.SecretManagerServiceClient()
    parent = f"projects/{PROJECT_ID}/secrets/{SECRET_ID}"
    
    # Convert payload to bytes
    payload_bytes = payload.encode("UTF-8")
    
    # Add the secret version
    response = client.add_secret_version(
        request={"parent": parent, "payload": {"data": payload_bytes}}
    )
    return response.name

@functions_framework.http
def generate_broker_auth(request):
    """HTTP Cloud Function to handle broker authentication via TOTP."""
    request_json = request.get_json(silent=True)
    
    # 1. Validate Input
    if not request_json or 'totp' not in request_json:
        return {"status": "error", "message": "Missing 'totp' in request body"}, 400
    
    totp = request_json['totp']
    
    try:

        validate_response = "error"
        
        # Initialize the NeoAPI client for login purposes
        client = NeoAPI(environment='prod', access_token=None, neo_fin_key=None, consumer_key=os.getenv('NEO_TOKEN'))    

        # 2. Authenticate with the broker using TOTP
        totp_response = client.totp_login(mobile_number=os.getenv('NEO_MOBILE'), ucc=os.getenv('NEO_UCC'), totp=totp)


        # Step 3: TOTP validation with MPIN (after getting TOTP success)
        if totp_response['data']['status'] == 'success':
            mpin = os.getenv('NEO_MPIN')  # You should set this in your .env file
            if mpin:
                validate_response = client.totp_validate(mpin=mpin)
                print("TOTP Validation Response:", validate_response)
            else:
                print("Please set NEO_MPIN in your .env file for validation")

        # 3. Save to Secret Manager
        secret_version_name = update_gcp_secret(json.dumps(validate_response))
        
        return {
            "status": "success",
            "message": "Credentials updated successfully",
            "secret_version": secret_version_name
        }, 200

    except Exception as e:
        return {"status": "error", "message": f"Failed to authenticate or save secret: {str(e)}"}, 500