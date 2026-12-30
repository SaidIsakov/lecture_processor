from dataclasses import dataclass
import io
from pathlib import Path
from fastapi import HTTPException, UploadFile, status
from types import MappingProxyType
from pypdf import PdfReader
import asyncio


@dataclass(frozen=True)
class FormatConfig:
  formats = MappingProxyType({
    ".txt": ["application/octet-stream", "text/plain"],
    ".md": ["multipart/form-data", "text/markdown"],
    ".pdf": ["application/pdf"]
  })

def validate_file(file: UploadFile) -> None:
  if file.content_type is not None and file.filename is not None:

    filename_suffix = Path(file.filename).suffix.lower()
    if filename_suffix not in FormatConfig.formats.keys() or file.content_type.lower() not in FormatConfig.formats[str(filename_suffix)]:
      raise HTTPException(
        status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
        detail="Unsupported file format"
      )

    if file.size is not None:
      if file.size > 2 * 10**6:
        raise HTTPException(
          status_code=status.HTTP_413_CONTENT_TOO_LARGE,
          detail="The file size must not exceed 2 megabytes."
        )
  else:
    raise HTTPException(
      status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
      detail="Invalid file"
      )


async def read_file(uploaded_file: UploadFile, filename_suffix: str):
  validate_file(uploaded_file)
  file = await uploaded_file.read()

  if filename_suffix.lower() == ".txt" or filename_suffix.lower() == ".md":
    try:
      file = file.decode(encoding="utf-8")
    except UnicodeDecodeError:
      raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Error decoding file"
        )
  else:
    file = await asyncio.to_thread(read_pdf_file, file)

  file = file.strip()
  if len(file) < 50 or len(file) > 20000:
    raise HTTPException(
      status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
      detail="The text file must contain between 50 and 20,000 characters."
    )

  return file



def read_pdf_file(file):
  txt_lecture = []
  try:
    file = PdfReader(io.BytesIO(file))
    for page in file.pages:
      txt_lecture.append(page.extract_text())
  except:
    raise HTTPException(
      status_code=status.HTTP_400_BAD_REQUEST,
      detail="Error decoding PDF file"
    )

  return "\n".join(txt_lecture)
