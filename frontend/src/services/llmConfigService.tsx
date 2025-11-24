// llmConfigService.tsx
import axios from 'axios';
import { API_BASE_URL } from '../config/constants';

const LLM_API_URL = `${API_BASE_URL}/llm/config`;

export interface LLMConfig {
    provider: string;
    model: string;
    is_conversational: boolean;
}

// Get the current configuration from localStorage or return default empty config
export const getCurrentLLMConfig = (): LLMConfig => {
    const savedConfig = localStorage.getItem('llmConfig');
    if (savedConfig) {
        try {
            return JSON.parse(savedConfig);
        } catch (e) {
            console.error('Failed to parse saved config', e);
            return { provider: '', model: '', is_conversational: false };
        }
    }
    return { provider: '', model: '', is_conversational: false };
};

// Save valid configuration to localStorage
export const saveLLMConfig = (config: LLMConfig): void => {
    if (config.provider && config.model){
        localStorage.setItem('llmConfig', JSON.stringify(config));
    }
};

// Fetch available providers from API
export const fetchLLMData = async (): Promise<{ name: string; available: boolean; models: string[] }[]> => {
    try {
        const response = await axios.get(`${LLM_API_URL}/llmData`);
        return response.data.llm_data;
    } catch (error) {
        console.error('Failed to fetch LLM data:', error);
        throw new Error('Failed to fetch LLM data');
    }
};
