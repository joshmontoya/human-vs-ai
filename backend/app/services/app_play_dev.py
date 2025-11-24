# backend/app/services/app_init.py

from typing import Dict, Any

from app.services.config.constants import PLAYER_TYPES, CHALLENGES
from app.services.llm.config.constants import PROVIDERS
from app.services.llm.ollama_service import check_ollama_status, get_ollama_models
from app.services.llm.api_llm_service import check_llm_status, get_provider_models


async def dev_play_init() -> Dict[str, Any] | None:
    """Backend console print instructions and selection input/return"""

    return_dict = {}
    
    print('\n ********** Welcome to Humans Vs. AI ********** \n')

    try:

        print('\n ***** Please select your game type ***** \n')
        for i, t in enumerate(PLAYER_TYPES):
            print(f'{t.ljust(25)}{str(i + 1).rjust(2)}')
        print('\n **************************************** \n')

        player_selection = input().strip()
        player_selection = PLAYER_TYPES[int(player_selection) - 1]
        return_dict['player_type'] = player_selection
        return_dict['llm_provider'] = None
        return_dict['model'] = None
        return_dict['is_conversational'] = False

        if player_selection in ('ai_only', 'vs'):

            print('\n ***** Please select your AI LLM provider ***** \n')
            for i, m in enumerate(PROVIDERS):
                print(f'{m.ljust(25)}{str(i + 1).rjust(2)}')
            print('\n ********************************************** \n')
        
            provider_selection = input().strip()
            provider_selection = PROVIDERS[int(provider_selection) - 1]

            return_dict['llm_provider'] = provider_selection
            
            if provider_selection == 'Ollama':
                ollama_response = check_ollama_status()
                print(f'\n{ollama_response['message']}')
                
                if ollama_response['is_available']:
                    model_response = get_ollama_models()
                    print(model_response['message'])
                    if model_response['models']:
                        avail_models = model_response['models']
                        print('\n ***** Please select which Ollama model to use ***** \n')
                        for i, m in enumerate(avail_models):
                            print(f'{m.ljust(50)}{str(i + 1).rjust(2)}')
                        print('\n *************************************************** \n')
                        model_selection = input().strip()
                        model_selection = avail_models[int(model_selection) - 1]
                        return_dict['model'] = model_selection
                    
                    else:
                        return
                
                else:
                    return
            
            else:
                llm_api_response = check_llm_status(provider=provider_selection)
                print(f'\n{llm_api_response['message']}')
                if llm_api_response['is_available']:
                    model_response = get_provider_models(provider=provider_selection)
                    print(model_response['message'])
                    if model_response['models']:
                        avail_models = model_response['models']
                        print(f'\n ***** Please select which {provider_selection} model to use ***** \n')
                        for i, m in enumerate(avail_models):
                            print(f'{m.ljust(50)}{str(i + 1).rjust(2)}')
                        print('\n *************************************************** \n')
                        model_selection = input().strip()
                        model_selection = avail_models[int(model_selection) - 1]
                        return_dict['model'] = model_selection

                

        
            reasoning_selection = input('Get AI reasoning?: ').strip()
            if reasoning_selection.lower() == 'y':
                return_dict['is_conversational'] = True
                

        print('\n ***** Please select your challenge ***** \n')
        for i, c in enumerate(CHALLENGES):
            print(f'{c.ljust(50)}{str(i + 1).rjust(2)}')
        print('\n **************************************** \n')
        
        challenge_selection = input().strip()
        challenge_selection = CHALLENGES[int(challenge_selection) - 1]
        return_dict['challenge'] = challenge_selection

        return return_dict
    

    except Exception as e:
        print(f'Error: {e}')
        return



