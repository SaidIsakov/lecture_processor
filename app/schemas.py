from pydantic import BaseModel, Field



class Prompt(BaseModel):
  prompt_text: str = Field(max_length=1000)

class PromptResponse(BaseModel):
  response: str


class LectureRequest(BaseModel):
  lecture_text: str = Field(min_length=50, max_length=20000)
  cards_count : int = Field(default=5, ge=1, le=20)
  subject: str | None = None

class Flashcard(BaseModel):
  question: str = Field(
    description="A question must be self-contained (without references such as 'as mentioned in the text') and should test a specific fact, formula, or cause-and-effect relationship."
  )
  answer: str = Field(
    description="Conciseness (1–3 sentences), precision, and strict adherence to the provided text, without inventing any facts."
  )
  topic: str = Field(
    description="A short tag or subtopic name (2–4 words) so that cards can be filtered by section on the frontend or in the database."
  )

class FlashcardDeck(BaseModel):
  cards: list[Flashcard] = Field(
    description="The cards should cover different points from the lecture and not duplicate one another."
  )


class LectureUploadResponse(BaseModel):
  filename: str | None
  subject: str | None
  message: str
