import uuid
from pathlib import Path

import boto3
from fastapi import UploadFile

from app.core.config import settings


class StorageService:
    async def save_temp_image(self, file: UploadFile) -> str:
        if settings.storage_mode == "s3" and settings.s3_bucket_name:
            return await self._save_to_s3(file)
        return await self._save_local(file)

    async def _save_local(self, file: UploadFile) -> str:
        ext = Path(file.filename or "upload.jpg").suffix or ".jpg"
        filename = f"{uuid.uuid4().hex}{ext}"
        path = Path(settings.local_upload_dir) / filename

        content = await file.read()
        path.write_bytes(content)
        return f"{settings.app_base_url}/uploads/{filename}"

    async def _save_to_s3(self, file: UploadFile) -> str:
        s3 = boto3.client("s3", region_name=settings.aws_region)
        ext = Path(file.filename or "upload.jpg").suffix or ".jpg"
        key = f"stylai-temp/{uuid.uuid4().hex}{ext}"
        body = await file.read()

        s3.put_object(
            Bucket=settings.s3_bucket_name,
            Key=key,
            Body=body,
            ContentType=file.content_type or "image/jpeg",
        )
        return f"https://{settings.s3_bucket_name}.s3.{settings.aws_region}.amazonaws.com/{key}"
