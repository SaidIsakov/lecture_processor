from enum import StrEnum
from fastapi import HTTPException
from google import genai
from langchain_core.output_parsers import StrOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from fastapi import status
from google.genai import types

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

DIMENSIONS = 768

class EmbeddingTaskType(StrEnum):
  RETRIEVAL_DOCUMENT = "RETRIEVAL_DOCUMENT"
  RETRIEVAL_QUERY = "RETRIEVAL_QUERY"


async def embed(text: list[str], task_type: EmbeddingTaskType):
  with genai.Client(api_key=settings.openai_key) as client:
    response = client.models.embed_content(
      model="gemini-embedding-2",
      contents=text,
      config=types.EmbedContentConfig(
        task_type=task_type,
        output_dimensionality=DIMENSIONS
      )
    )
  if response.embeddings is not None:
    return [embeding.values for embeding in response.embeddings]
  raise HTTPException(
    status_code=status.HTTP_400_BAD_REQUEST,
    detail="Failed to convert data into vectors"
  )


async def ask_llm(contents: list):
  """
  We ask the LLM a question and get an answer
  """
  # ai_msg = await chat_chain.ainvoke({"prompt_text": prompt_text})
  client = genai.Client(api_key=settings.openai_key)
  response = await client.aio.models.generate_content(
    model='gemini-3.5-flash-lite',
    contents=contents,
    config=types.GenerateContentConfig(
      system_instruction=
      """
        Answer the question directly and to the point, without using introductory phrases such as "in the provided text," "according to the context," or "the material states."
        The model must answer the user's question based solely on the provided context and must honestly state if the answer is not contained within the text.
      """
      )
    )

  return response.text
