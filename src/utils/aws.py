import boto3
from src.utils.config import settings


def aws_client(service: str, **kwargs):
    """boto3 client using the keys from settings (falls back to the default AWS credential chain)."""
    creds = {}
    if settings.AWS_ACCESS_KEY_ID and settings.AWS_SECRET_ACCESS_KEY:
        creds = {
            "aws_access_key_id": settings.AWS_ACCESS_KEY_ID,
            "aws_secret_access_key": settings.AWS_SECRET_ACCESS_KEY.get_secret_value(),
        }
    return boto3.client(service, region_name=settings.AWS_DEFAULT_REGION, **creds, **kwargs)