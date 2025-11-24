from typing import Dict, Tuple
from uuid import uuid4
from app.services.word_guess.word_guess_service import WordGuess, Answer


class WordGuessGameManager:
    def __init__(self):
        # {game_id: {'human': WordGuess, 'llm': WordGuess}}
        self.games: Dict[str, Dict[str, WordGuess]] = {}
    
    def get_games_dict(self) -> Dict[str, Dict[str, WordGuess]]:
        return self.games
    
    def create_human_game(
            self,
            #user_name: str # TODO: incorporate with User/profiles
        ) -> Tuple[str, WordGuess]:
        """Create a new human game and return (game_id, game_object)"""
        answer_obj = Answer()
        game_id = str(uuid4())
        
        # Create the human WordGuess instance
        human_game = WordGuess(answer_obj=answer_obj, game_id=game_id)
        
        # Store in our games dictionary with human player only
        self.games[game_id] = {'human': human_game}
        
        return game_id, human_game
    
    def get_game(self, game_id: str) -> Dict[str, WordGuess] | None:
        return self.games.get(game_id)
    
    def add_llm_player(
            self,
            game_id: str,
            provider: str,
            model: str,
            is_conversational: bool
        ) -> WordGuess | None:
        """Add an LLM player to an existing game"""
        if game_id not in self.games:
            return None
        
        # Get the existing associated human game
        game_entry = self.games[game_id]
        
        # Create LLM WordGuess obj using the same answer (shared Answer object)
        answer_obj = Answer()
        answer_obj.answer = game_entry['human'].answer
        llm_game = WordGuess(
            answer_obj=answer_obj,
            player_type='llm',
            game_id=game_id, 
            llm_provider=provider,
            llm_model=model,
            llm_is_conversational=is_conversational
        )
        
        # Add AI player to the existing entry
        game_entry['llm'] = llm_game

        return llm_game
    
    def remove_game(self, game_id: str) -> bool:
        if game_id in self.games:
            del self.games[game_id]
            return True
        return False
    
    def get_all_games(self) -> Dict[str, Dict[str, WordGuess]]:
        return self.games.copy()  # Return a copy to prevent external modification

# Create a singleton instance
game_manager = WordGuessGameManager()