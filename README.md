# NEO Token Save Function

A Google Cloud Function that handles broker authentication via TOTP (Time-based One-Time Password) and securely saves credentials to GCP Secret Manager.

## Overview

This project provides an HTTP Cloud Function that:
- Authenticates with the NEO broker API using TOTP-based login
- Validates authentication with MPIN
- Saves broker credentials to GCP Secret Manager for secure storage

## Prerequisites

- Google Cloud Platform (GCP) project with Secret Manager enabled
- NEO broker account with API credentials
- Python 3.11+
- `gcloud` CLI configured

## Setup

### 1. Environment Variables

Create a `.env` file in the project root with the following variables:

```
NEO_TOKEN=<your_neo_consumer_key>
NEO_MOBILE=<your_registered_mobile_number>
NEO_UCC=<your_neo_ucc>
NEO_MPIN=<your_neo_mpin>
```

### 2. GCP Configuration

Update the following in `main.py`:
- `PROJECT_ID`: Your GCP project ID (currently: `795383211266`)
- `SECRET_ID`: Your GCP Secret Manager secret ID (currently: `NEO_CREDENTIALS`)

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## Usage

### Local Testing

The function expects a POST request with a JSON body containing the TOTP:

```bash
curl -X POST http://localhost:8080 \
  -H "Content-Type: application/json" \
  -d '{"totp": "123456"}'
```

### Deploy to Google Cloud Functions

```bash
gcloud functions deploy save-neo-token --gen2 --runtime=python310 --region=asia-south1 --trigger-http --entry-point=generate_broker_auth --no-allow-unauthenticated
```

## API Response

**Success (200):**
```json
{
  "status": "success",
  "message": "Credentials updated successfully",
  "secret_version": "<secret_version_name>"
}
```

**Error (400/500):**
```json
{
  "status": "error",
  "message": "<error_description>"
}
```

## Dependencies

See `requirements.txt` for the complete list of dependencies.

## Security Notes

- Store credentials in environment variables or GCP Secret Manager, never hardcode them
- Use HTTPS only for production deployments
- The function uses IAM roles to access Secret Manager
