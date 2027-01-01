from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
from pathlib import Path
from contextlib import asynccontextmanager

from .services.ai_chat import generate_flashcards, ask_llm
from .schemas import FlashcardDeck, LectureRequest, LectureUploadResponse
from .services.file_parser import read_file
from .db.database import init_db, search
from .services.lectures import process_lecture_upload


@asynccontextmanager
async def lifespan(app: FastAPI):
  await init_db()

  yield

app = FastAPI(lifespan=lifespan)


@app.post("/generate_cards", response_model=FlashcardDeck, description="Input lecture data")
async def generate_cards(
  payload: LectureRequest,
):
  """
    Generate cards Relying on JSON format lecture
  """
  answer = await generate_flashcards(
    payload.cards_count,
    payload.lecture_text,
    payload.subject
  )

  return answer


@app.post("/generate_cards_from_file", response_model=FlashcardDeck)
async def generate_cards_from_file(
  cards_count: int = Form(default=5, ge=1, le=20),
  subject: str | None =  Form(),
  file: UploadFile = File()
):
  """
    Uploaded your file and LLM crete for you cards
  """
  answer = await generate_flashcards(
    cards_count=cards_count,
    subject=subject,
    lecture_text=await read_file(uploaded_file=file, filename_suffix=Path(file.filename).suffix.lower())
  )

  return answer


@app.post("/uploade_lecture", response_model=LectureUploadResponse)
async def uploade_lecture(
  subject: str | None =  Form(default=None),
  uploaded_file: UploadFile = File()
):
  """
    Uploaded yout lecture
  """
  message = await process_lecture_upload(uploaded_file=uploaded_file, subject=subject)

  return LectureUploadResponse(
    filename=uploaded_file.filename,
    subject=subject,
    message=message
  )


@app.post("/ask_about_lecture")
async def ask_about_lecture(
  quation: str = Form(),
  subject: str | None = Form(default=None)
):
  """
    LLM check you quation in database and will provide an answer based solely on the uploaded lectures
  """

  instruction = f"""
    "quation": {quation},
    "context": {await search(quation=quation, subject=subject)}
  """

  data = {
    "answer": await ask_llm(contents=[instruction])
  }
  return JSONResponse(data)
