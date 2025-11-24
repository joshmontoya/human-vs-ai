import os
from typing import List, Dict

from dotenv import load_dotenv

from openai import AsyncOpenAI
from bs4 import BeautifulSoup

from app.services.llm.config.constants import MAX_TOKEN_VAL

load_dotenv()


class LLM:
    """Represents an LLM assistant or agent object for local or public model configuration and use"""
    def __init__(
        self,
        provider: str,
        model: str | None = None,
        is_conversational: bool = False
    ):
        self.provider = provider.upper()
        self.is_conversational = is_conversational

        # Get API values for client
        self.base_url = os.environ.get(f'{self.provider}_BASE_URL')
        self.api_key = os.environ.get(f'{self.provider}_API_KEY')
        self.model = os.environ.get(f'{self.provider}_DEFAULT_MODEL') if not model else model
        
        # Create client attribute
        self.client = self.init_client()


    def init_client(self) -> AsyncOpenAI:
        """Initializes AsyncOpenAI client using object API credentials"""
        return AsyncOpenAI(
            base_url=self.base_url,
            api_key=self.api_key
        )


    async def get_llm_response(self, context: List[Dict[str, str]]):
        """Instance class for getting client chat response from context"""

        # LLM client chat call/response generation from passed context window message
        try:

            client_params = {
                "model": self.model,
                "messages": context,
                # "temperature": 0.5,
                # "top_p": 1.0
            }
            
            max_token_val = MAX_TOKEN_VAL

            if self.provider and self.provider.lower() == 'openai':
                client_params["max_completion_tokens"] = max_token_val
            else:
                client_params["max_tokens"] = max_token_val

            response = await self.client.chat.completions.create(
                **client_params
            )

            response_content = response.choices[0].message.content

        except Exception as e:
            print(f"Error during llm client call: {e}") 
            return None  # Return None to indicate failure
        
        try:
            if response_content:  # Verify response
                # Handle Mistral thinking model:
                if isinstance(response_content, list):
                    for content in response_content:
                        if content.get('type') != 'thinking':
                            return content.get('text')
                
                # Attempt to handle qwen or deepseek thinking models:
                if '<think>' in response_content and isinstance(response_content, str):
                    soup = BeautifulSoup(response_content, 'html.parser')
                    filtered = soup.find('think')
                    if filtered:
                        filtered.decompose()
                    response_content = soup.get_text()

                if isinstance(response_content, str):
                    response_content = response_content.strip()
                return response_content
        
        except AttributeError:
            print("Invalid response from model.")
            return None