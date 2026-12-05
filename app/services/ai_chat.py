from langchain_google_genai import ChatGoogleGenerativeAI
from app.settings import settings


llm = ChatGoogleGenerativeAI(
  api_key=settings.openai_key,
  model='gemini-3.5-flash-lite',
)


async def invoke_llm(prompt_text: str):
  ai_msg = await llm.ainvoke(prompt_text)
  return ai_msg.text
