from fastapi import FastAPI

from .services.ai_chat import invoke_llm
from .schemas import Prompt, PromptResponse


app = FastAPI()

@app.post("/ask_ai", response_model=PromptResponse)
async def ask_ai(payload: Prompt):
  answer = await invoke_llm(prompt_text=payload.prompt_text)
  return PromptResponse(response=answer)
