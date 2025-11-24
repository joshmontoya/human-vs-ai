# backend/app/services/word_guess/word_guess.py

import asyncio
from uuid import uuid4

# For dev console input/print
from concurrent.futures import ThreadPoolExecutor
import sys
import aioconsole

from app.services.word_guess import word_guess_service as wg


## Below 2 functions related to asynchronous print operation handling (dev/testing)
# Create a single thread pool executor for all console printing
print_executor = ThreadPoolExecutor(max_workers=1)


async def safe_print(*args, **kwargs):
    """Safely print from async context using thread pool"""
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(print_executor, lambda: print(*args, **kwargs))


async def safe_print_flush(*args, **kwargs):
    """Safely print with flush handling"""
    loop = asyncio.get_event_loop()
    # Inner function that does the actual printing
    def _print_with_flush():
        print(*args, **kwargs)
        sys.stdout.flush()  # Force flush
    
    await loop.run_in_executor(print_executor, _print_with_flush)



async def gameplay(
        player_type: str,
        llm_provider: str | None = None,
        llm_model: str | None = None,
        llm_is_conversational: bool = False
    ):
    """Main gameplay function that handles applicable gameplay type function calls based on user selection"""
    answer_obj = wg.Answer()
    game_id = str(uuid4())

    if player_type == 'human_only':
        await _human_play(answer_obj=answer_obj, game_id=game_id)

    elif player_type == 'ai_only':

        await _ai_play(
            answer_obj=answer_obj,
            game_id=game_id,
            llm_provider=llm_provider, #type: ignore
            llm_model=llm_model,
            is_conversational=llm_is_conversational
        )

    else:

        ai_history = []

        await asyncio.gather(
            _human_play(answer_obj=answer_obj, game_id=game_id),
            _ai_play(
                answer_obj=answer_obj,
                game_id=game_id,
                llm_provider=llm_provider, #type: ignore
                llm_model=llm_model,
                is_conversational=llm_is_conversational,
                is_hidden=True,
                history=ai_history
            )
        )

        if ai_history:
            print('\n ~~~~~ AI gameplay history ~~~~~ \n')
            for step in ai_history:
                await safe_print_flush(step)


async def _human_play(answer_obj: wg.Answer, game_id: str):

    player_type = 'human'    
    
    word_guess = wg.WordGuess(answer_obj=answer_obj, game_id=game_id)

    while word_guess.game_status == 'P':

        user_input = await aioconsole.ainput('\nPlease enter guess: ')
        if user_input.lower() == 'x':
            print(f"The answer was: {word_guess.answer}")
            break

        human_guess = list(user_input)

        human_response = await word_guess.set_guess(human_guess)

        if human_response['guess_validity'] in ('N', 'L', 'AG'):
            print_statement(
                player_type=player_type, 
                header='Notification',
                msg=human_response['validity_msg']
            )
        else:
            print_statement(
                player_type=player_type, 
                header='Guesses'
            )
            for hg in human_response['guesses']:
                human_guess_list = []
                for ltr in hg:
                    human_guess_list.append(print_letter_state(ltr=ltr))
                print(' | '.join(human_guess_list))
            if word_guess.game_status == 'W':
                print(f'\n{human_response['game_response']}')
            elif word_guess.game_status == 'L':
                print(f'\n{human_response['game_response']}')
                print(f'The answer was: {word_guess.answer}')
            else:
                print("\nKeyboard:\n")
                temp_kb_list = []
                for row in human_response['letters']:
                    for ltr in row:
                        temp_kb_list.append(print_letter_state(ltr=ltr))
                    print(' '.join(temp_kb_list))
                    print()
                    temp_kb_list = []


async def _ai_play(
    answer_obj: wg.Answer,
    game_id: str,
    llm_provider: str,
    llm_model: str | None,
    is_conversational: bool,
    is_hidden: bool = False,
    history: list | None = None
    ) -> None | list:

    player_type = 'llm'
    
    word_guess = wg.WordGuess(
        answer_obj=answer_obj,
        game_id=game_id,
        player_type=player_type,
        llm_provider=llm_provider,
        llm_model=llm_model,
        llm_is_conversational=is_conversational
    )

    if history is None:
        history = []

    while word_guess.game_status == 'P':
        
        llm_guess = await word_guess.llm_guess()

        if llm_guess:
            guess = llm_guess['last_guess']
            if not is_hidden:
                print_statement(
                    player_type=player_type, 
                    header='AI guess',
                    msg=guess
                )
            else:
                history.append(history_statement(header='AI guess', msg=guess))

            if is_conversational:
                reasoning = llm_guess['llm_reasoning_history'][-1]
                if not is_hidden:
                    print_statement(
                        player_type=player_type, 
                        header='AI Reasoning',
                        msg=reasoning
                    )
                else:
                    history.append(history_statement(header='AI Reasoning', msg=reasoning))

            if llm_guess['guess_validity'] in ('L', 'N', 'AG'):
                if not is_hidden:
                    print_statement(
                        player_type=player_type, 
                        header='Notification',
                        msg=llm_guess['validity_msg']
                    )
                else:
                    history.append(history_statement(header='Notification', msg=llm_guess['validity_msg']))
            else:
                if not is_hidden:
                    print_statement(
                        player_type=player_type, 
                        header='Guesses'
                    )
                else:
                    history.append(history_statement(header='Guesses'))

                for guess in llm_guess['guesses']:
                    temp_guess_list = []
                    for ltr in guess:
                        temp_guess_list.append(print_letter_state(ltr=ltr))
                    if not is_hidden:
                        print(' | '.join(temp_guess_list))
                    else:
                        history.append(' | '.join(temp_guess_list))
                if word_guess.game_status != 'P':
                    if word_guess.game_status == 'W':
                        win_msg = 'LLM Won'
                        if not is_hidden:
                            print(f'\n{win_msg}')
                        else:
                            history.append(f'\n{win_msg}')

                    elif word_guess.game_status == 'L':
                        lose_msg = f'LLM Lost. The answer was: {word_guess.answer}.'
                        if not is_hidden:
                            print(f'\n{lose_msg}')
                        else:
                            history.append(f'\n{lose_msg}')
                    
                    if not is_hidden:
                        print_statement(
                            player_type=player_type, 
                            header='AI final response',
                            msg=llm_guess['llm_final_response']
                        )
                    else:
                        history.append(history_statement(header='AI final response', msg=llm_guess['llm_final_response']))

        else:
            break

    if not is_hidden:
        return history
    
    return None


def print_statement(player_type: str, header: str = '', msg: str = ''):
    """Helper function for human and ai play console output (backend only)"""
    if player_type == 'human':
        decorator = ' ***** '
    else:
        decorator = ' ~~~~~ '
    
    print(f'\n{decorator}{header}{decorator}\n{msg}\n')


def history_statement(header: str = '', msg: str = ''):
    """Helper function for ai play background history assignment for later console output (backend only)"""
    decorator = ' ~~~~~ '
    return f'\n{decorator}{header}{decorator}\n{msg}\n'


def print_letter_state(ltr: wg.Letter) -> str:
    """Helper function for human play to show letters and their state (in guesses and keyboard console presentation)"""
    if ltr.state == 'P':
        return f"++{ltr.value}++"
    if ltr.state == 'NT':
        return f"~~{ltr.value}~~"
    if ltr.state == 'N':
        return f"--{ltr.value}--"
    return ltr.value


