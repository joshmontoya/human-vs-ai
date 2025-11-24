# backend/create_tables.py
from app.db.base import Base
from app.db.engine import engine
from app.models.word_guess_models.word_model import Word
from app.models.word_guess_models.wg_model import WordGuess

def main() -> None:
    """Create/Recreate all database tables based on defined models."""

    # Delete all tables (if applicable)
    print("Dropping all tables (if applicable)...")
    Base.metadata.drop_all(bind=engine)
    
    # Create/Recreate all tables
    print("Creating all tables...")
    Base.metadata.create_all(bind=engine)

    print("Done!")

if __name__ == "__main__":
    main()