from fastapi import FastAPI

from .services.ai_chat import invoke_llm, generate_flashcards
from .schemas import Prompt, PromptResponse, FlashcardDeck, LectureRequest


app = FastAPI()

@app.post("/ask_ai", response_model=PromptResponse)
async def ask_ai(payload: Prompt):
  answer = await invoke_llm(prompt_text=payload.prompt_text)
  return PromptResponse(response=answer)


@app.post("/generate_cards", response_model=FlashcardDeck)
async def generate_cards(payload: LectureRequest):
  answer = await generate_flashcards(
    payload.cards_count,
    payload.lecture_text,
    payload.subject
  )

  return answer
