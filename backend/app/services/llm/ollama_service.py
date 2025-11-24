
from typing import Dict, Any

import requests

def check_ollama_status() -> Dict[str, Any]:
    """
    Check if Ollama server is running.
    
    Returns:
        dict: Status information with codes
            - 'status': HTTP status code or custom error codes
            - 'message': descriptive message about the status
            - 'is_available': boolean indicating if server is accessible
    """
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        
        if response.status_code == 200:
            return {
                'status': 200,
                'message': 'Ollama server is running and accessible',
                'is_available': True
            }
        else:
            return {
                'status': response.status_code,
                'message': f'Ollama server returned HTTP {response.status_code}',
                'is_available': False
            }
            
    except requests.exceptions.ConnectionError:
        return {
            'status': 503,  # Service Unavailable
            'message': 'Ollama server is not running or not accessible at localhost:11434',
            'is_available': False
        }
    except requests.exceptions.Timeout:
        return {
            'status': 408,  # Request Timeout
            'message': 'Request timed out - Ollama might be slow to respond',
            'is_available': False
        }
    except Exception as e:
        return {
            'status': 500,  # Internal Server Error
            'message': f'Unexpected error: {str(e)}',
            'is_available': False
        }


def get_ollama_models() -> Dict[str, Any]:
    """
    Get list of available models from Ollama server.
    
    Returns:
        dict: Model data or error information
            - 'status': HTTP status code or error codes
            - 'message': descriptive message
            - 'models': list of model dictionaries (when successful) or None
    """
    
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        response.raise_for_status()
        
        models_data = response.json()
        models = [m.get('name') for m in models_data.get('models')]
        return {
            'status': 200,
            'message': 'Successfully retrieved models',
            'models': models
        }
        
    except requests.exceptions.RequestException as e:
        return {
            'status': 500,
            'message': f'Error retrieving models: {str(e)}',
            'models': None
        }
    except Exception as e:
        return {
            'status': 500,
            'message': f'Unexpected error: {str(e)}',
            'models': None
        }