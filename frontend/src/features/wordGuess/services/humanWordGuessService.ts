import axios from 'axios';
import { API_BASE_URL } from '../../../config/constants';

const HUMAN_WG_API_URL = `${API_BASE_URL}/human-word-guess`;

export const startNewGame = async () => {
    const response = await axios.post(`${HUMAN_WG_API_URL}/new-game`);
    return response.data;
};

export const makeGuess = async (gameId: string, guess: string[]) => {
    const response = await axios.post(`${HUMAN_WG_API_URL}/guess/${gameId}`, guess);
    return response.data;
};