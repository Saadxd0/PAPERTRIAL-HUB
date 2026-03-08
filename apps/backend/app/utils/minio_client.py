import io
import uuid
from datetime import timedelta
from typing import Optional

from minio import Minio
from minio.error import S3Error

from app.core.config import settings


class MinIOClient:
    def __init__(self):
        self._client: Optional[Minio] = None

    @property
    def client(self) -> Minio:
        if self._client is None:
            self._client = Minio(
                endpoint=settings.MINIO_ENDPOINT,
                access_key=settings.MINIO_ACCESS_KEY,
                secret_key=settings.MINIO_SECRET_KEY,
                secure=settings.MINIO_SECURE,
            )
        return self._client

    def ensure_bucket(self, bucket: str) -> None:
        if not self.client.bucket_exists(bucket):
            self.client.make_bucket(bucket)

    def upload_file(
        self,
        bucket: str,
        file_content: bytes,
        file_name: str,
        content_type: str,
    ) -> str:
        self.ensure_bucket(bucket)

        ext = file_name.rsplit(".", 1)[-1] if "." in file_name else ""
        object_key = f"documents/{uuid.uuid4().hex}/{file_name}"

        self.client.put_object(
            bucket_name=bucket,
            object_name=object_key,
            data=io.BytesIO(file_content),
            length=len(file_content),
            content_type=content_type,
        )
        return object_key

    def get_presigned_url(self, bucket: str, object_key: str, expires: int = 3600) -> str:
        url = self.client.presigned_get_object(
            bucket_name=bucket,
            object_name=object_key,
            expires=timedelta(seconds=expires),
        )
        return url

    def get_object(self, bucket: str, object_key: str) -> bytes:
        response = self.client.get_object(bucket_name=bucket, object_name=object_key)
        return response.read()

    def delete_object(self, bucket: str, object_key: str) -> None:
        self.client.remove_object(bucket_name=bucket, object_name=object_key)


minio_client = MinIOClient()
