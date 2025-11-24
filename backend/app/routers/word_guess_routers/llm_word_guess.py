
from fastapi import APIRouter, HTTPException, Body
from app.core.word_guess_game_manager import game_manager

router = APIRouter(prefix="/api/llm-word-guess")


@router.post("/initialize-play/{game_id}")
async def initialize_play(
    game_id: str,
    provider: str = Body(...),
    model: str = Body(...),
    is_conversational: bool = Body(...)
):
    """Create a new AI/LLM game (add to existing default human game already created)"""
    try:
        # Add LLM game object to existing game entry in server
        llm_game = game_manager.add_llm_player(
            game_id=game_id,
            provider=provider,
            model=model,
            is_conversational=is_conversational
        )
        if not llm_game:
            raise HTTPException(status_code=404, detail="Game not found")
        
        return {
            "game_id": game_id,
            "keyboard": llm_game.split_letters,
            "guesses": llm_game.guesses,
            "game_status": llm_game.game_status
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e
    

@router.post("/guess/{game_id}")
async def make_guess(game_id: str):

    try:
        # Get game entry in server
        game_entry = game_manager.get_game(game_id=game_id)

        if not game_entry:
            raise HTTPException(status_code=404, detail="Game not found")

        if "llm" in game_entry:
            game = game_entry["llm"]
        else:
            raise HTTPException(status_code=404, detail="Player not found")

        result = await game.llm_guess()

        return {
            "game_id": game_id,
            "game_status": result.get("game_status"),
            "last_guess": result.get("last_guess"),
            "guess_validity": result.get("guess_validity"),
            "validity_msg": result.get("validity_msg"),
            "keyboard": result.get("letters"),
            "guesses": result.get("guesses"),
            "game_response": result.get("game_response"),
            "llm_reasoning_history": result.get("llm_reasoning_history"),
            "answer": result.get("answer"),
            "llm_final_response": result.get("llm_final_response")
        }
    
    except Exception as e:
            raise HTTPException(status_code=500, detail=str(e)) from e
