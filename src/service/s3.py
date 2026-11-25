"""S3 uploads and presigned download links."""

from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from src.utils.aws import aws_client
from src.utils.config import settings
from src.utils.logger import logger

URL_EXPIRY = 300  # seconds a download link stays valid
_s3 = aws_client("s3", config=Config(signature_version="s3v4"))


class StorageError(Exception):
    pass


def upload(key: str, data: bytes, content_type: str) -> str:
    try:
        _s3.put_object(Bucket=settings.S3_BUCKET, Key=key, Body=data, ContentType=content_type)
    except (BotoCoreError, ClientError) as exc:
        logger.exception("S3 upload failed key=%s", key)
        raise StorageError("Upload failed") from exc
    return f"s3://{settings.S3_BUCKET}/{key}"


def presigned_url(key: str, filename: str) -> str:
    try:
        return _s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": settings.S3_BUCKET, "Key": key,
                    "ResponseContentDisposition": f'inline; filename="{filename}"'},
            ExpiresIn=URL_EXPIRY,
        )
    except (BotoCoreError, ClientError) as exc:
        logger.exception("Presign failed key=%s", key)
        raise StorageError("Could not create link") from exc