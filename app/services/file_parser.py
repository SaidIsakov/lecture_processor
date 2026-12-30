from dataclasses import dataclass
from pathlib import Path
from fastapi import HTTPException, UploadFile, status
from types import MappingProxyType


@dataclass(frozen=True)
class FormatConfig:
  formats = MappingProxyType({
    ".txt": ["application/octet-stream", "text/plain"],
    ".md": ["multipart/form-data", "text/markdown"]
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


async def read_file(uploaded_file: UploadFile):
  validate_file(uploaded_file)

  file = await uploaded_file.read()

  try:
    file = file.decode(encoding="utf-8")
  except UnicodeDecodeError:
    raise HTTPException(
      status_code=status.HTTP_400_BAD_REQUEST,
      detail="Error decoding file"
      )
  file = file.strip()
  if len(file) < 50 or len(file) > 20000:
    raise HTTPException(
      status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
      detail="The text file must contain between 50 and 20,000 characters."
    )

  return file


