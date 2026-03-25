"""
Constants for the cloud functions.
"""


class CloudFunctionsConstants:
    """
    Cloud Functions Module Const
    """
    BIGQUERY_PROJECT_ID = '<PROJECT_ID>'
    BIGQUERY_DATASET_ID = 'webhook_test'
    TABLE_ID = f'{BIGQUERY_PROJECT_ID}.{BIGQUERY_DATASET_ID}.webhook_test'
    SECRET_PROJECT_ID = '<PROJECT_ID>'
    TOKEN = '<SECRET_NAME>'
    SECRET_VERSION = 'latest'
    LOGGING_PROJECT_ID = '<PROJECT_ID>'
