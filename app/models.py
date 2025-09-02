from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from pydantic import BaseModel, Field
from typing import Optional, Dict
from .db import Base

class Question(Base):
    __tablename__ = "questions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    grade: Mapped[str] = mapped_column(String(16), index=True)      # "10","11","12"
    subject: Mapped[str] = mapped_column(String(32), index=True, default="Toan")
    topic: Mapped[str] = mapped_column(String(64), index=True, default="")
    difficulty: Mapped[int] = mapped_column(Integer, default=2)     # 1-5
    tags: Mapped[str] = mapped_column(String(256), default="")      # CSV tags
    stem: Mapped[str] = mapped_column(Text)                         # đề (LaTeX/Plain)
    options_json: Mapped[str] = mapped_column(Text, default="")     # JSON string for A-D
    answer: Mapped[str] = mapped_column(String(8), default="A")
    explanation: Mapped[str] = mapped_column(Text, default="")
    source: Mapped[str] = mapped_column(String(128), default="")

class QuestionCreate(BaseModel):
    grade: str = "12"
    subject: str = "Toan"
    topic: str = ""
    difficulty: int = 2
    tags: str = ""
    stem: str
    options: Dict[str, str] = Field(default_factory=dict)  # {"A": "...", "B": "...", ...}
    answer: str = "A"
    explanation: str = ""
    source: str = ""

class QuestionUpdate(BaseModel):
    grade: Optional[str] = None
    subject: Optional[str] = None
    topic: Optional[str] = None
    difficulty: Optional[int] = None
    tags: Optional[str] = None
    stem: Optional[str] = None
    options: Optional[Dict[str, str]] = None
    answer: Optional[str] = None
    explanation: Optional[str] = None
    source: Optional[str] = None

class QuestionOut(BaseModel):
    id: int
    grade: str
    subject: str
    topic: str
    difficulty: int
    tags: str
    stem: str
    options: Dict[str, str]
    answer: str
    explanation: str
    source: str

    class Config:
        from_attributes = True
