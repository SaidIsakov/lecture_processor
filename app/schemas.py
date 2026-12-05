from pydantic import BaseModel, Field



class Prompt(BaseModel):
  prompt_text: str = Field(max_length=1000)

class PromptResponse(BaseModel):
  response: str
  
