import hashlib
from fastapi import HTTPException, UploadFile, status
from pathlib import Path

from app.db.database import check_file_in_db, index_document
from app.services.file_parser import read_file


async def process_lecture_upload(uploaded_file: UploadFile, subject: str | None) -> str:
  file_hash = (hashlib.sha256(await uploaded_file.read())).hexdigest()
  filename = uploaded_file.filename
  await uploaded_file.seek(0)
  file_exists = await check_file_in_db(file_hash=file_hash)

  if filename is None:
    raise HTTPException(
      status_code=status.HTTP_400_BAD_REQUEST,
      detail="File name missing"
    )

  if file_exists is False:
    texts = await read_file(uploaded_file=uploaded_file, filename_suffix=Path(filename).suffix.lower())

    await index_document(texts=[texts], filename=filename, subject=subject, file_hash=file_hash)

    return "The lecture has been successfully uploaded."

  return "This lecture has already been uploaded."
