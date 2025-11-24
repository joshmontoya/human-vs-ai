import axios from 'axios';
import { API_BASE_URL } from '../../../config/constants';
import type { LLMConfig } from '../../../services/llmConfigService';

const LLM_WORD_GUESS_API_URL = `${API_BASE_URL}/llm-word-guess`;

export const initializeLLMWordGuess = async (gameId: string, config: LLMConfig) => {
    const response = await axios.post(`${LLM_WORD_GUESS_API_URL}/initialize-play/${gameId}`, config);
    return response.data;
};

export const getLLMGuess = async (gameId: string) => {
    const response = await axios.post(`${LLM_WORD_GUESS_API_URL}/guess/${gameId}`);
    return response.data;
};
