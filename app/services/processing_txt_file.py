from fastapi import HTTPException, UploadFile, status



def validate_txt_file(file: UploadFile) -> None:
  if file.content_type is not None and file.filename is not None:
    if file.content_type.lower() not in ["application/octet-stream", "text/plain"] or (file.filename.lower()).endswith(".txt") is False:
      raise HTTPException(
        status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
        detail="Upload only txt file."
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
      detail="Invalid txt file"
      )


async def read_txt_file(file: UploadFile):
  validate_txt_file(file)

  txt_file = await file.read()

  try:
    txt_file = txt_file.decode(encoding="utf-8")
  except UnicodeDecodeError:
    raise HTTPException(
      status_code=status.HTTP_400_BAD_REQUEST,
      detail="Error decoding file"
      )
  txt_file = txt_file.strip()
  if len(txt_file) < 50 or len(txt_file) > 20000:
    raise HTTPException(
      status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
      detail="The text file must contain between 50 and 20,000 characters."
    )

  return txt_file
