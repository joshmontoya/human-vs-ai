# backend/app/models/word_guess_models/wg_model.py
import datetime
from sqlalchemy import Column, Integer, String, DateTime
from app.db.base import Base

class WordGuess(Base):
    __tablename__ = "word_guess_games"
    
    id = Column(Integer, primary_key=True, index=True)  # Primary key
    game_id = Column(String(36), index=True, nullable=False)  # UUID as string (36 characters)
    player_type = Column(String(10), index=True, nullable=False)  # 'human' or 'llm'
    num_valid_guesses = Column(Integer, default=0, nullable=False)  # Number of valid guesses made
    answer_word = Column(String(15), index=True, nullable=False)  # The answer word
    valid_guesses = Column(String(500))  # Comma-separated list of guesses
    final_game_status = Column(String(1), index=True)  # 'W', 'L' or NULL for unfinished
    ai_freak_out = Column(String(1), index=True)  # 'Y', 'N' or NULL for n/a
    llm_provider = Column(String(30), index=True)  # LLM provider or NULL for n/a
    llm_model = Column(String(100), index=True)  # LLM model or NULL for n/a
    
    # timestamps
    created_at = Column(
        DateTime,
        default=lambda: datetime.datetime.now(datetime.timezone.utc),
        nullable=False
    )
    updated_at = Column(
        DateTime,
        default=lambda: datetime.datetime.now(datetime.timezone.utc),
        onupdate=lambda: datetime.datetime.now(datetime.timezone.utc),
        nullable=False
    )