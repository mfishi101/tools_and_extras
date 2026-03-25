import json
import logging
import warnings
from datetime import datetime

import functions_framework
import google.cloud.logging
from google.cloud import bigquery
from google.cloud import secretmanager

from constants import CloudFunctionsConstants

# Initialize BigQuery client once
client = bigquery.Client()

logging_client = google.cloud.logging.Client(project=CloudFunctionsConstants.LOGGING_PROJECT_ID)
logging_client.setup_logging()
warnings.filterwarnings('ignore')


def get_secret(project_id, secret_id):
    try:
        version_id = CloudFunctionsConstants.SECRET_VERSION
        # Create Secret Version Reference
        name = f"projects/{project_id}/secrets/{secret_id}/versions/{version_id}"
        # Instantiate Secret Manager Client
        secret_client = secretmanager.SecretManagerServiceClient()
        # Get Response
        response = secret_client.access_secret_version(request={"name": name})
        # Extract 'Plain Text' Key
        secret_key = response.payload.data.decode("UTF-8")
        return secret_key
    except Exception as e:
        logging.error(f'Unable to fetch secrets from the secret manager: {str(e)}')
        raise


@functions_framework.http
def webhook_to_bigquery(request):
    """Receives webhook data and writes it to BigQuery."""
    try:
        AUTH_TOKEN = get_secret(CloudFunctionsConstants.SECRET_PROJECT_ID, CloudFunctionsConstants.TOKEN)

        # Extract 'Authorization' header
        auth_header = request.headers.get("Authorization")

        # # Validate the token
        if not auth_header or auth_header != f"Bearer {AUTH_TOKEN}":
            return {"status": "error", "message": "Unauthorized"}, 401

        # Parse JSON payload from the request body
        request_json = request.get_json(silent=True, force=True)

        if not request_json:
            return {"status": "error", "message": "Invalid JSON payload"}, 400

        # Extract data (adjust field mappings as per your webhook)
        data = {
            "event_id": request_json.get("id", ""),
            "event_name": request_json.get("name", ""),
            "event_time": datetime.utcnow().isoformat(),
            "event_payload": json.dumps(request_json)  # Store full raw payload
        }

        # Insert data into BigQuery
        errors = client.insert_rows_json(CloudFunctionsConstants.TABLE_ID, [data])  # Pass list of rows

        if errors:
            logging.error(f"Errors while inserting rows: {errors}")
            return {"status": "error", "message": "Data insertion failed", "errors": errors}, 500

        return {"status": "success", "message": "Data inserted successfully"}, 200

    except Exception as e:
        logging.error(f"Exception occurred: {str(e)}")
        return {"status": "error", "message": str(e)}, 500
