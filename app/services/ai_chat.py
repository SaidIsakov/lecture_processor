from fastapi import HTTPException
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from fastapi import status, File, UploadFile

from app.settings import settings
from app.schemas import FlashcardDeck

llm = ChatGoogleGenerativeAI(
  api_key=settings.openai_key,
  model='gemini-3.5-flash-lite',
  timeout=30
)

# Create CardsPromtTemplate and structure answer
cards_prompt_template = PromptTemplate.from_template(
    template="""You are my teaching methods instructor. Your task is to create subject-specific {subject} flashcards. Count of cards {cards_count}. Lecture text: {lecture_text}"""
  )
structured_output = llm.with_structured_output(FlashcardDeck)
flashcards_chain = cards_prompt_template | structured_output


# Create CardsPromtTemplate
chat_template = PromptTemplate.from_template(
    template="""
    You are my best friend. Speak to me with warm words. My quetion: {prompt_text}
    """
  )
chat_chain = chat_template | llm | StrOutputParser()


async def invoke_llm(prompt_text: str):
  """
  We ask the LLM a question and get an answer
  """
  ai_msg = await chat_chain.ainvoke({"prompt_text": prompt_text})

  return ai_msg



async def generate_flashcards(
    cards_count: int,
    lecture_text: str,
    subject: str | None = None
):
  """
  LLM creates cards
  """
  try:
    ai_msg = await flashcards_chain.ainvoke(
    {
      "cards_count" : cards_count,
      "lecture_text": lecture_text,
      "subject": subject or "General"
     }
    )
  except:
    raise HTTPException(
      status_code=status.HTTP_502_BAD_GATEWAY,
      detail="Error while accessing the card generation service"
    )
  return ai_msg


