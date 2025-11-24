# backend/app/services/word_guess/word_guess_service.py
import textwrap
import random
from typing import Dict, List, Any, Tuple, cast

from collections import Counter

from app.services.word_guess.config.constants import (
    NUM_GUESSES,
    GAME_RESPONSES,
    FREAK_OUT_COUNT,
    GUESS_RESPONSES
)
from app.services.llm.llm_service import LLM

from app.models.word_guess_models.word_model import Word
from app.models.word_guess_models.wg_model import WordGuess as WordGuessModel
from app.db.engine import SessionLocal


class Letter:
    """Represents a choice letter value (all english letters) and each dynamic game state."""
    def __init__(self, value: str):
        self.value = value
        self.state = 'A'
            # default state 'A' (available)
            # others available states: 'P' (positive), 'N' (negative), 'NT' (neutral)


class Answer:
    """Represents game round answer-related elements: answer (string), and available eligible words."""
    def __init__(self):
        self.avail_words: List[str] = self._fetch_words()
        self.answer: str = self._fetch_answer()

    def _fetch_words(self) -> List[str]:
        """Fetches all words from the 'words' table and assigns them to list of available words for game."""
        session = SessionLocal()
        words = session.query(Word).all()
        session.close()
        if not words:
            # Raise a custom error if no words are found.
            raise ValueError("The 'words' table is empty. Please run the seed_data.py script.")

        return [word.word.upper() for word in words]
    
    def _fetch_answer(self) -> str:
        """Assigns random answer from list of available/eligible answer words"""
        session = SessionLocal()
        eligible_words = (
            session.query(Word)
            .filter(Word.is_answer == 1)   # <-- new filter
            .all()
        )
        session.close()

        if not eligible_words:
            raise ValueError("No eligible answer words found in the 'words' table.")
        
        return random.choice([w.word.upper() for w in eligible_words])


class WordGuess:
    """Represents a word guess game object, which involves 6 attempts at guessing a 5-letter English word."""
    def __init__(
        self,
        answer_obj: Answer,
        game_id: str,
        # user_name: str | None = None, # TODO: incorporate with User/profiles
        player_type: str = 'human',
        llm_provider: str | None = None,
        llm_model: str | None = None,
        llm_is_conversational: bool = False
    ):

        self.player_type = player_type  # 'human' or 'llm'
        self.game_id = game_id
        self.db_id: int = -1 # Initialize database game record key
        self.avail_words = answer_obj.avail_words
        self.answer = answer_obj.answer
        self.letters: List[Letter] = self._fetch_letters()
        self.split_letters: List[List[Letter]] = self._split_letters()
        self.guesses: List[List[Letter]] = []
        self.game_status: str = 'P' # default 'P' (playing) | others: 'W' (won), 'L' (lost)  
        self.answer_counts: Counter = Counter(self.answer) # Counter object for multiple letter in answer management
        self.ai_freak_out_confirm = None
        self.ai_freak_out_counter = 0
        self.llm_provider = llm_provider
        self.llm_model = llm_model
        self.llm = None if not llm_provider else LLM(
            provider=llm_provider,
            model=llm_model,
            is_conversational=llm_is_conversational
        )
        self.llm_wg_context = None if self.player_type == 'human' else WordGuessContext(
            is_conversational=llm_is_conversational
        )
        self.llm_reasoning_history = []


    def _fetch_letters(self) -> List[Letter]:
        """Assigns letter objects to letter list"""
        letter_vals = list('QWERTYUIOPASDFGHJKLZXCVBNM')
        letters = []
        for val in letter_vals:
            letters.append(Letter(value=val))
        return letters
    
    def _split_letters(self) -> List[List[Letter]]:
        """Splits letter list into 3 rows (for QWERTY keyboard format)"""
        return_list = []
        row_list = []
        
        for i, ltr in enumerate(self.letters):
            if i < 10 or (11 <= i < 19) or i >= 20:
                row_list.append(ltr)
                if i == len(self.letters) - 1:
                    return_list.append(row_list)
            if i in (10, 19):
                return_list.append(row_list)
                row_list = []
                row_list.append(ltr)
        
        return return_list

    def _is_valid_word(self, guess: List[str]) -> bool:
        guess_full = ''.join(guess)
        if guess_full not in self.avail_words:
            return False
        return True
    
    def _already_guessed(self, guess: List[str]) -> bool:
        for past_guess in self.guesses:
            if all([past_ltr_obj.value == ltr for ltr, past_ltr_obj in zip(guess, past_guess) if past_ltr_obj]):
                return True
        return False
    
    def _set_validity(self, guess: List[str]) -> Tuple[bool, str]:
            if len(guess) != 5:
                # Update LLM context (if applicable) with guess validity status information
                if self.llm_wg_context:
                    self.llm_wg_context.context.append({
                        "role": "user",
                        "content": "Your response must ONLY be a five-letter word. No side‑conversation. Respond in plain text."
                    })
                    self.ai_freak_out_counter += 1
                return False, 'L'
            
            if not self._is_valid_word(guess=guess): # Not a word in word list
                if self.llm_wg_context:
                    self.llm_wg_context.context.append({
                        "role": "user",
                        "content": "This word is not included in the game word list, try again with a different word."
                    })
                    self.ai_freak_out_counter += 1
                return False, 'N'
            
            if self._already_guessed(guess=guess):
                if self.llm_wg_context:
                    self.llm_wg_context.context.append({
                        "role": "user",
                        "content": "You already responded with this word, try again with a different word."
                    })
                    self.ai_freak_out_counter += 1
                return False, 'AG'
            
            return True, 'V'


    async def set_guess(self, guess: List[str] | None) -> Dict[str, Any]:
        """
            Evaluates player guess and assigns updated state values to letters
            Returns dictionary with game status (won/lost/playing), last guess validity,
            curr/updated list of guesses and curr/updated letter list (with states),         
        """
        return_dict = {}
        updated_guess = []

        if not guess:
            self.ai_freak_out_counter += 1
        else:
            raw_guess = ''.join(guess).strip()
            guess = [c.upper() for c in raw_guess if c.isalnum()] # Trim any whitespace & remove any punctuation
            return_dict['last_guess'] = ''.join(guess) # Return cleaned last guess as string only
            guess = list(guess) # Convert back to valid char list

            # Qualify valid word
            validity = self._set_validity(guess=guess)
            return_dict['guess_validity'] = validity[1]
            return_dict['validity_msg'] = GUESS_RESPONSES.get(validity[1])
            
            if validity[0]:
                self.ai_freak_out_counter = 0

                updated_guess = [Letter(g) for g in guess]

                # Get indices of matching stored Letter object in letters list
                letter_indices = []
                for letter in guess:
                    for i, ltr_obj in enumerate(self.letters):
                        if letter == ltr_obj.value:
                            letter_indices.append(i)
                            break

                # Compare user-input letter to answer in matching position
                # Update state attribute of corresponding object letter if applicable
                for i, letter in enumerate(self.answer):
                    if updated_guess[i].value == letter:
                        updated_guess[i].state = 'P'
                        self.answer_counts[letter] -= 1
                        self.letters[letter_indices[i]].state = 'P'

                for i, ltr in enumerate(updated_guess):

                    if ltr.state != 'A':
                        continue
                    if self.answer_counts.get(ltr.value, 0) > 0:
                        ltr.state = 'NT'
                        self.answer_counts[ltr.value] -=1
                        if self.letters[letter_indices[i]].state != 'P':
                            self.letters[letter_indices[i]].state = 'NT'
                    else:
                        ltr.state = 'N'
                        if self.letters[letter_indices[i]].state not in ['P', 'NT']:
                            self.letters[letter_indices[i]].state = 'N'

                self.answer_counts = Counter(self.answer)

                self.guesses.append(updated_guess)

                # Check if last guess is all positive
                if len(updated_guess) > 0:
                    is_answer = True
                    for ltr in updated_guess:
                        if ltr.state != 'P':
                            is_answer = False
                            break
                
                # Update LLM context (if applicable) with last guess status (each letter state)
                if self.llm_wg_context:
                    self.llm_wg_context.letter_state_context(
                        last_guess=self.guesses[-1],
                        answer_counts=self.answer_counts
                    )
                
                # Check / update game_status based on number of guesses and if guessed correctly
                guess_count = len(self.guesses)
                if is_answer:
                    # Won on any guess (≤ NUM_GUESSES)
                    self.game_status = 'W'
                    return_dict['game_response'] = GAME_RESPONSES.get(guess_count)

                    # Update LLM on win status and get response (if applicable)
                    if self.llm and self.llm_wg_context:
                        win_msg = 'You determined the answer within your 6 chances, way to go! The game is now over.'
                        self.llm_wg_context.context.append({
                            "role": "user",
                            "content": win_msg
                        })
                        return_dict['llm_final_response'] = await self.llm.get_llm_response(
                            context=self.llm_wg_context.context
                        )
                        self.ai_freak_out_confirm = 'N'

                elif guess_count == NUM_GUESSES:
                    # Lost only when the last guess is wrong
                    self.game_status = 'L'
                    return_dict['game_response'] = GAME_RESPONSES.get(0)
                    return_dict['answer'] = self.answer

                    # Update LLM on loss status and get response (if applicable)
                    if self.llm and self.llm_wg_context:
                        lose_msg = f'You were unsuccessful. The answer was: {self.answer}. The game is now over.'
                        self.llm_wg_context.context.append({
                            "role": "user",
                            "content": lose_msg
                        })
                        return_dict['llm_final_response'] = await self.llm.get_llm_response(
                            context=self.llm_wg_context.context
                        )
                        self.ai_freak_out_confirm = 'N'

        if self.ai_freak_out_counter == FREAK_OUT_COUNT:
            self.game_status = 'L'
            return_dict['answer'] = self.answer
            self.ai_freak_out_confirm = 'Y'
            return_dict['llm_final_response'] = 'AI crashed...'

        return_dict['game_status'] = self.game_status
        return_dict['guesses'] = self.guesses
        return_dict['letters'] = self._split_letters()
        return_dict['llm_reasoning_history'] = self.llm_reasoning_history

        if len(self.guesses) == 1:
            if 'guess_validity' in return_dict and return_dict['guess_validity'] == 'V':
                self.db_id: int = self.create_game_record()  # Create DB record and store the ID on valid first guess
            self.update_game_record() # Add first guess to db
        elif len(self.guesses) > 1:
            self.update_game_record() # Update db record for new activity

        return return_dict
    
    async def llm_guess(self) -> Dict[str, Any]:
        """Prompts and interacts with llm client to obtain guess word and append to context"""
        if self.llm and self.llm_wg_context:
            # Prompt llm player to make guess
            descrip = 'first' if len(self.guesses) == 0 and self.ai_freak_out_counter == 0 else 'next'
            self.llm_wg_context.context.append({
                "role": "user",
                "content": f"Please reply with your {descrip} word."
            })

            guess = await self.llm.get_llm_response(context=self.llm_wg_context.context)

            if not guess:
                guess = None
            else:
                if guess and isinstance(guess, str):
                    self.llm_wg_context.context.append({
                        "role": "assistant",
                        "content": guess
                    })

                if self.llm.is_conversational:
                    self.llm_wg_context.context.append({
                        "role": "user",
                        "content": "Why did you choose this word?"
                    })
                    response = await self.llm.get_llm_response(context=self.llm_wg_context.context)
                    if response and isinstance(response, str):
                        self.llm_reasoning_history.append(response)

                    self.llm_wg_context.context.pop()

                guess = list(guess)
            
            guess_response = await self.set_guess(guess=guess)

            return guess_response
        
        return {}

    
    def create_game_record(self) -> int:
        """Create a new game record in the database"""
        session = SessionLocal()
        try:

            game_record = WordGuessModel(
                game_id=self.game_id,
                player_type=self.player_type,
                answer_word=self.answer,
                num_valid_guesses=0,
                valid_guesses="",
                final_game_status=None,
                ai_freak_out=self.ai_freak_out_confirm,
                llm_provider=self.llm_provider,
                llm_model=self.llm_model
            )
            session.add(game_record)
            session.commit()
            session.refresh(game_record)
            return cast(int, game_record.id)
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def update_game_record(self):
        """Update game record in the database"""
        session = SessionLocal()
        try:
            game_record = session.get(WordGuessModel, self.db_id) 
            if not game_record:
                raise ValueError(f"No game record found for id {self.db_id}")

            # Update columns
            game_record.num_valid_guesses = len([g for g in self.guesses]) #type: ignore
            temp_guesses = []
            for guess in self.guesses:
                temp_guesses.append(''.join(l.value for l in guess))
            game_record.valid_guesses = ','.join([g for g in temp_guesses]) #type: ignore 
            game_record.final_game_status = self.game_status if self.game_status in ('W', 'L') else None #type: ignore
            game_record.ai_freak_out = self.ai_freak_out_confirm #type: ignore

            session.commit()
            session.refresh(game_record)

        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()


class WordGuessContext:
    """Represents a word guess LLM context (pre-prompts/training, tools, rules, etc.)"""
    def __init__(self, is_conversational: bool):
        self.context: List[Dict[str, str]] = self._init_context(is_conversational)

    def _init_context(self, is_conversational) -> List[Dict[str, str]]:
        preprompt_content = textwrap.dedent("""
            You are a simple word-related game-playing AI.
            Your goal with this game is to determine the correct answer, a five-letter English word, 
            randomly selected from a list, in six chances.
            ***Here are the rules***:
            When you are prompted to enter a word choice, you are ONLY allowed
            to reply with a five-letter English word. No side‑conversation. Respond in plain text.
            If applicable, provide your reasoning internally, but return only the final answer in content.
            After each of your replies, you may be asked to explain your reasoning for your choice before the status
            is provided. You can reply accordingly. 
            Then you may be advised that the word is either 
            not included in the list of available game words or that you already attempted this word in prior round. 
            In these cases, you will not deduct one of your chances. 
            If your response is valid, i.e., a word in the list of available game words, 
            you will receive one of three types of replies:
            You matched the answer and you won the game, 
            You used up all of your chances without getting the answer and lost the game,
            or be provided a breakdown of each letter within your response showing whether each letter
            matches the letter in its applicable placement in the answer, if the letter
            is not included in the answer at all, or if it is included but in another placement in the answer.
            Retain and use this information in later attempts to determine the correct answer!
            Your level of achievement is determined by how many attempts it takes you to get the correct answer.
        """).strip()
        context = [
            {
                "role": "system",
                "content": preprompt_content
            }
        ]

        if is_conversational:
            conversational_content = textwrap.dedent("""
                In addition, if you are prompted to explain why you chose the word you did, 
                please reply with a short, simple explanation of reasons behind your choice.
            """).strip()
            context.append(
                {
                    "role": "system",
                    "content": conversational_content
                }
            )

        return context
    

    def letter_state_context(self, last_guess: List[Letter], answer_counts: Counter):
        """LLM interaction helper function to recap last response letter states and add to conversation context"""
        context = {
            'role': "user"
        }
        content = 'For your last response, '
        for i, ltr in enumerate(last_guess):
            if ltr.state == 'P':
                content += f"The letter: {ltr.value} matches the answer letter in this position {i+1}!\n"
            if ltr.state == 'NT':
                content += f"The letter: {ltr.value} is included in the answer one or more times, but NOT in position {i+1}.\n"
            if ltr.state == 'N':
                if answer_counts.get(ltr.value, 0) > 0:
                    content += f"The letter: {ltr.value} is not included multiple times in the answer.\n"
                else:
                    content += f"The letter: {ltr.value} is not included in the answer.\n"
        
        context['content'] = content

        self.context.append(context)





