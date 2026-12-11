import boto3

from botocore.config import Config

from app.core.config import (
    NEON_STORAGE_ENDPOINT,
    NEON_STORAGE_ACCESS_KEY_ID,
    NEON_STORAGE_SECRET_ACCESS_KEY,
    NEON_STORAGE_REGION,
)


storage_client = boto3.client(
    "s3",
    endpoint_url=NEON_STORAGE_ENDPOINT,
    aws_access_key_id=NEON_STORAGE_ACCESS_KEY_ID,
    aws_secret_access_key=NEON_STORAGE_SECRET_ACCESS_KEY,
    region_name=NEON_STORAGE_REGION,
    config=Config(
        signature_version="s3v4",
        s3={
            "addressing_style": "path",
        },
        connect_timeout=10,
        read_timeout=60,
        retries={
            "max_attempts": 3,
            "mode": "standard",
        },
    ),
)