import asyncio
import json

import aioboto3
from botocore.config import Config
from botocore.exceptions import ClientError

from footnotes.config import get_settings


def public_read_policy(bucket: str) -> dict[str, object]:
    return {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Effect": "Allow",
                "Principal": "*",
                "Action": ["s3:GetObject"],
                "Resource": [f"arn:aws:s3:::{bucket}/*"],
            }
        ],
    }


async def main() -> None:
    settings = get_settings()
    session = aioboto3.Session()
    async with session.client(
        "s3",
        endpoint_url=settings.s3_endpoint_url,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key,
        region_name="us-east-1",
        config=Config(s3={"addressing_style": "path"}),
    ) as s3:
        try:
            await s3.create_bucket(Bucket=settings.s3_bucket)
            print(f"created bucket {settings.s3_bucket}")
        except ClientError as error:
            if error.response["Error"]["Code"] != "BucketAlreadyOwnedByYou":
                raise
            print(f"bucket {settings.s3_bucket} already exists")

        await s3.put_bucket_policy(
            Bucket=settings.s3_bucket,
            Policy=json.dumps(public_read_policy(settings.s3_bucket)),
        )
        print("public read policy applied")


asyncio.run(main())
