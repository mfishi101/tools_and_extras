Create Table for webhook events

```
CREATE TABLE
  `tfs-production-data-lakehouse.webhook_test.webhook_test`( event_id STRING,
    event_name STRING,
    event_time TIMESTAMP,
    event_payload JSON)
PARTITION BY
  DATE(_PARTITIONTIME);
```

Deploy webhook to GBQ

```
gcloud functions deploy webhooks_to_gbq \
    --gen2 \
    --runtime python310 \
    --entry-point webhook_to_bigquery \
    --trigger-http \
    --max-instances=5 \
    --region europe-west1 \
    --project tfs-production-data-lakehouse \
    --service-account tfs-dlh-cloud-modules@tfs-production-data-lakehouse.iam.gserviceaccount.com \
    --allow-unauthenticated \
    --source webhooks_to_gbq \
    --memory 512MB \
    --timeout 540s
```

Testing Data

```
curl -X POST https://europe-west1-tfs-production-data-lakehouse.cloudfunctions.net/webhooks_to_gbq \
         -H "Authorization: Bearer your-auth-token" \
         -H "Content-Type: application/json" \
         -d '{
               "id": "12345",
               "name": "test_event",
               "details": "Sample payload"
             }'
```