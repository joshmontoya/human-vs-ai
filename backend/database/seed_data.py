# backend/database/seed_data.py
from typing import Dict, cast

from app.db.engine import SessionLocal

from database.db_words import word_list_generator, answer_ind_list_generator
from app.models.word_guess_models.word_model import Word
from app.models.word_guess_models.wg_model import WordGuess

def seed_words_table():
    """Seed 'words' db table with available words and potential answer indicator vals"""

    session = SessionLocal()

    # Get word and definition lists from list generator functions
    print("Generating word list and answer indicator lists from csv file...")
    word_list, answer_ind_list = word_list_generator(), answer_ind_list_generator()

    mappings = [
        {"word": w, "is_answer": i}
        for w, i in zip(word_list, answer_ind_list)
    ]

    # Add values to table
    print(f"Inserting {len(mappings)} words into the words table...")
    session.bulk_insert_mappings(Word.__mapper__, mappings=mappings)

    # Commit changes to db
    session.commit()


def update_words_table():
    """
    Align the 'words' table with any updates to data source.

    * **Insert** any new rows that have been added to data source
    * **Update** the 'is_answer' flag for rows that already exist but whose flag changed
    * **Delete** any rows that no longer exist in the data source.
    """

    session = SessionLocal()

    # Get current/updated word list from word_list_generator program function
    print("Generating updated word list and answer indicator lists from csv file...")
    word_list, answer_ind_list = word_list_generator(), answer_ind_list_generator()

    # Create list of words currently in table
    curr_words = session.query(Word.word).all()
    curr_words = [word[0] for word in curr_words]

    # Add words to table if not already present
    new_words = set(word_list) - set(curr_words)
    if new_words:
        print(f"New words found. Inserting {len(new_words)} new words into the words table...")
        new_mappings = [
            {"word": w, "is_answer": answer_ind_list[word_list.index(w)]}
            for w in new_words
        ]
        session.bulk_insert_mappings(Word.__mapper__, new_mappings)

    # Update existing rows where is_answer flag is changed
    common_words = set(word_list) & set(curr_words)
    if common_words:
        print("Updating words table with any applicable changes to answer eligibility (if applicable)...")
        word_to_id: Dict[str, int] = {
            w.word: cast(int, w.id)
            for w in session.query(Word).filter(Word.word.in_(common_words)).all()
        } # type: ignore[assignment]
        update_mappings = [
            {"id": word_to_id[w], "is_answer": answer_ind_list[word_list.index(w)]} # type ignore 
            for w in common_words
        ]
        session.bulk_update_mappings(Word.__mapper__, update_mappings)

    # Remove any words from db that were removed from data source
    missing_words = list(set(curr_words) - set(word_list))
    if missing_words:
        print(f"Removed words found. Deleting {len(missing_words)} words from the words table...")
        session.query(Word).filter(Word.word.in_(missing_words)).delete(
            synchronize_session=False
        )
    
    # Commit changes to db
    session.commit()


def clear_word_guess_games_table():
    """Delete all records from word_guess_games table"""
    session = SessionLocal()

    # Delete all records from table
    print("Clearing all records from the word_guess_games table...")
    session.query(WordGuess).delete(synchronize_session=False)

    # Commit changes to db
    session.commit()
