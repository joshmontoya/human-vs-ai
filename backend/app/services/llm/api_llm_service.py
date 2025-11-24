
import os

from typing import Dict, Any

import requests

from dotenv import load_dotenv

load_dotenv()


def check_llm_status(provider: str) -> Dict[str, Any]:
    """
    Check if able to connect to LLM API with secure user credentials.
    
    Returns:
        dict: Status information with codes
            - 'status': HTTP status code or custom error codes
            - 'message': descriptive message about the status
            - 'is_available': boolean indicating if server is accessible
    """
    try:

        base_url = os.environ.get(f'{provider.upper()}_BASE_URL')
        api_key = os.environ.get(f'{provider.upper()}_API_KEY')

        if provider == "Google":
            url = f"{base_url}/models?key={api_key}"
            response = requests.get(url=url, timeout=5)
            response.raise_for_status()

        elif provider in ("OpenAI", "Mistral"):
            url = f"{base_url}/models"
            headers = {"Authorization": f"Bearer {api_key}"}
            response = requests.get(url=url, headers=headers, timeout=5)
            response.raise_for_status()
        
        if response.status_code == 200:
            return {
                'status': 200,
                'message': f'{provider} credentials validated, API accessible',
                'is_available': True
            }
        
        return {
            'status': response.status_code,
            'message': f'API request returned HTTP {response.status_code}',
            'is_available': False
        }
            
    except requests.exceptions.ConnectionError:
        return {
            'status': 503,  # Service Unavailable
            'message': 'Connection Error',
            'is_available': False
        }
    except requests.exceptions.Timeout:
        return {
            'status': 408,  # Request Timeout
            'message': f'Request timed out - {provider} might be slow to respond',
            'is_available': False
        }
    except Exception as e:
        return {
            'status': 500,  # Internal Server Error
            'message': f'Unexpected error: {str(e)}',
            'is_available': False
        }


def get_provider_models(provider: str) -> Dict[str, Any]:
    """
    Get list of available models from LLM API provider.
    
    Returns:
        dict: Model data or error information
            - 'status': HTTP status code or error codes
            - 'message': descriptive message
            - 'models': list of model dictionaries (when successful) or None
    """
    
    try:
        base_url = os.environ.get(f'{provider.upper()}_BASE_URL')
        api_key = os.environ.get(f'{provider.upper()}_API_KEY')
        models = None

        if provider == "Google":
            url = f"{base_url}/models?key={api_key}"
            response = requests.get(url=url, timeout=5)
            response.raise_for_status()
            
            models_data = response.json()
            models = [m.get('name') for m in models_data.get('models')]

        elif provider in ("OpenAI", "Mistral"):
            url = f"{base_url}/models"
            headers = {"Authorization": f"Bearer {api_key}"}
            response = requests.get(url=url, headers=headers, timeout=5)
            response.raise_for_status()
            
            models_data = response.json()
            models = [m.get('id') for m in models_data['data']]
        
        return {
            'status': 200,
            'message': 'Successfully retrieved models',
            'models': models
        }
        
    except requests.exceptions.RequestException as e:
        return {
            'status': 500,
            'message': f'Error retrieving models: {str(e)}',
            'models': models
        }
    except Exception as e:
        return {
            'status': 500,
            'message': f'Unexpected error: {str(e)}',
            'models': models
        }