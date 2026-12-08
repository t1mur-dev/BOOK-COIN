from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict

class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    author: str = Field(default="", max_length=200)
    description: str = ""
    category: str = "General"

class BookOut(BaseModel):
    id: int
    title: str
    author: str
    description: str
    category: str
    model_config = ConfigDict(from_attributes=True)

class ReadingCreate(BaseModel):
    user_id: int = Field(gt=0)
    book_id: int = Field(gt=0)

class QuestionCreate(BaseModel):
    prompt: str = Field(min_length=5)
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_option: str = Field(pattern="^[ABCD]$")

class ReviewSubmit(BaseModel):
    body: str = Field(min_length=100, description="A meaningful review, at least 100 characters")

class QuestionsSubmit(BaseModel):
    questions: list[QuestionCreate] = Field(min_length=5, max_length=30)

class RewardCreate(BaseModel):
    user_id: int = Field(gt=0)
    amount: Decimal = Field(gt=0)
    note: str = Field(default="", max_length=500)
