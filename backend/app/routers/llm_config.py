
from typing import List

from pydantic import BaseModel
from fastapi import APIRouter, HTTPException

from app.services.llm.config.constants import PROVIDERS
from app.services.llm.ollama_service import check_ollama_status, get_ollama_models
from app.services.llm.api_llm_service import check_llm_status, get_provider_models

router = APIRouter(prefix="/api/llm/config")

class LLMConfig(BaseModel):
    provider: str
    model: str
    is_conversational: bool = False

class LLMData(BaseModel):
    name: str
    available: bool
    models: List[str]

@router.get("/llmData")
async def get_llm_data():
    """Get list of available LLM providers, status, models"""
    try:
        llm_data: List[LLMData] = []
        for provider in PROVIDERS:
            temp_llm_data = LLMData(name=provider, available=False, models=[])
            if provider == "Ollama":
                status_response = check_ollama_status()
                print(f"Ollama status response: {status_response['status']} | {status_response['message']}")
                temp_llm_data.available = status_response["is_available"]
                if status_response["is_available"]:
                    models_response = get_ollama_models()
                    print(f"Ollama models response: {models_response['status']} | {models_response['message']}")
                    temp_llm_data.models = models_response["models"]
                else:
                    temp_llm_data.models = []
            else:
                status_response = check_llm_status(provider)
                print(f"{provider} status response: {status_response['status']} | {status_response['message']}")
                temp_llm_data.available = status_response["is_available"]
                if status_response["is_available"]:
                    models_response = get_provider_models(provider)
                    print(f"{provider} models response: {models_response['status']} | {models_response['message']}")
                    temp_llm_data.models = models_response["models"]
                else:
                    temp_llm_data.models = []

            llm_data.append(temp_llm_data)

        return {"llm_data": llm_data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/initialize")
async def initialize_llm_config(config: LLMConfig):
    """Initialize LLM with given configuration"""
    try:
        # In a real implementation, this would initialize the actual LLM service
        return {
            "provider": config.provider,
            "model": config.model,
            "is_conversational": config.is_conversational
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))