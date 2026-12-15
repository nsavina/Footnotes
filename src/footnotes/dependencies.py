from typing import Annotated

from fastapi import Depends

from footnotes.config import get_settings
from footnotes.storage import ObjectStorage, S3ObjectStorage


def get_storage() -> ObjectStorage:
    settings = get_settings()
    return S3ObjectStorage(
        endpoint_url=settings.s3_endpoint_url,
        access_key=settings.s3_access_key,
        secret_key=settings.s3_secret_key,
        bucket=settings.s3_bucket,
        public_url=settings.s3_public_url,
    )


StorageDep = Annotated[ObjectStorage, Depends(get_storage)]
