
from typing import List
from fastapi import APIRouter, HTTPException
from app.core.word_guess_game_manager import game_manager

router = APIRouter(prefix="/api/human-word-guess")


@router.post("/new-game")
async def new_game():
    """Create a new game (default human)"""
    try:
        # Create new game in server
        game_id, human_game = game_manager.create_human_game()
        
        return {
            "game_id": game_id,
            "keyboard": human_game.split_letters,
            "guesses": human_game.guesses,
            "game_status": human_game.game_status
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e

@router.post("/guess/{game_id}")
async def make_guess(game_id: str, guess: List[str]):
    """Accept human guess data and return updated game state"""
    try:
        # Get game entry in server
        game_entry = game_manager.get_game(game_id=game_id)

        if not game_entry:
            raise HTTPException(status_code=404, detail="Game not found")

        if "human" in game_entry:
            game = game_entry["human"]
        else:
            raise HTTPException(status_code=404, detail="Player not found")

        result = await game.set_guess(guess)

        return {
            "game_id": game_id,
            "game_status": result.get("game_status"),
            "guess_validity": result.get("guess_validity"),
            "validity_msg": result.get("validity_msg"),
            "keyboard": result.get("letters"),
            "guesses": result.get("guesses"),
            "game_response": result.get("game_response"),
            "answer": result.get("answer")
        }
    
    except Exception as e:
            raise HTTPException(status_code=500, detail=str(e)) from e
