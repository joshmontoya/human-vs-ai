# backend/app/models/word_model.py
from sqlalchemy import Column, Integer, String, Boolean
from app.db.base import Base

class Word(Base):
    __tablename__ = "words"
    id = Column(Integer, primary_key=True, index=True) # Primary key
    word = Column(String, unique=True, index=True) # Unique word
    is_answer = Column(Boolean, index=True) # Boolean (0/1) if available word for use as game answer