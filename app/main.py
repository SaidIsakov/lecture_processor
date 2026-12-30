from fastapi import FastAPI, UploadFile, File, Form
from pathlib import Path

from .services.ai_chat import invoke_llm, generate_flashcards
from .schemas import Prompt, PromptResponse, FlashcardDeck, LectureRequest
from .services.file_parser import read_file


app = FastAPI()

@app.post("/ask_ai", response_model=PromptResponse)
async def ask_ai(payload: Prompt):
  answer = await invoke_llm(prompt_text=payload.prompt_text)
  return PromptResponse(response=answer)


@app.post("/generate_cards", response_model=FlashcardDeck, description="Input lecture data")
async def generate_cards(
  payload: LectureRequest,
):
  """
    Only JSON support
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

  answer = await generate_flashcards(
    cards_count=cards_count,
    subject=subject,
    lecture_text=await read_file(uploaded_file=file, filename_suffix=Path(file.filename).suffix.lower())
  )

  return answer
