from uuid import UUID

from app.core.neon_storage import storage_client
from app.core.config import NEON_STORAGE_BUCKET


def _validate_storage_path(file_path: str):
    if not isinstance(file_path, str):
        raise ValueError("Invalid document storage path.")

    if not file_path.endswith(".pdf"):
        raise ValueError("Only PDF storage paths are allowed.")

    try:
        document_id = UUID(file_path.removesuffix(".pdf"))

        if file_path != f"{document_id}.pdf":
            raise ValueError("Invalid document storage path.")

    except ValueError:
        raise ValueError("Invalid document storage path.")


def upload_pdf(file_path: str, file_content: bytes):
    _validate_storage_path(file_path)

    return storage_client.put_object(
        Bucket=NEON_STORAGE_BUCKET,
        Key=file_path,
        Body=file_content,
        ContentType="application/pdf",
        IfNoneMatch="*",
    )


def download_pdf(file_path: str) -> bytes:
    _validate_storage_path(file_path)

    response = storage_client.get_object(
        Bucket=NEON_STORAGE_BUCKET,
        Key=file_path,
    )

    body = response["Body"]

    try:
        return body.read()
    finally:
        body.close()


def delete_pdf(file_path: str):
    _validate_storage_path(file_path)

    return storage_client.delete_object(
        Bucket=NEON_STORAGE_BUCKET,
        Key=file_path,
    )