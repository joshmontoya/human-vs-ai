import asyncio
from app.services.word_guess.word_guess_dev import gameplay as wg_gameplay
from app.services.app_play_dev import dev_play_init


async def main():
    user_selections = await dev_play_init()

    if user_selections:
        if user_selections['challenge'] == 'Word Guess':
            if user_selections['player_type'] in ('ai_only', 'vs'):
                await wg_gameplay(
                player_type=user_selections['player_type'],
                llm_provider=user_selections['llm_provider'],
                llm_model=user_selections['model'],
                llm_is_conversational=user_selections['is_conversational']
            )
            else:
                await wg_gameplay(
                    player_type=user_selections['player_type']
                )

if __name__ == '__main__':
    asyncio.run(main())
