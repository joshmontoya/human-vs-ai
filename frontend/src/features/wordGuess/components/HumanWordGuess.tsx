import { useState, useEffect, useRef } from 'react';
import { startNewGame, makeGuess } from '../services/humanWordGuessService';
import { useLLMConfig } from '../../../context/LLMConfigContext';
import '../style/word-guess.css';
import humanIcon from '../../../assets/icons/nerdy-512x512.png';
import { PulseLoader } from 'react-spinners';
import 'react-toastify/dist/ReactToastify.css';
import { GRID_ROW_ANIM_TIME, delayedToast } from '../../../utils/helpers';

// Simplified types based on backend response
type LetterState = 'P' | 'NT' | 'N' | 'A'; // Present | Not in Position | Not Present | Active

interface BackendLetter {
    value: string;
    state: LetterState;
}

interface BackendGuess {
    value: string;
    state: LetterState;
}

interface BackendResponse {
    game_id: string;
    keyboard: BackendLetter[][];
    guesses: BackendGuess[][];
    game_status: 'P' | 'W' | 'L'; // Playing | Won | Lost
    game_response: string;
    answer: string;
    guess_validity: 'V' | 'N' | 'L' | 'AG'; // Valid | Not word in list | Invalid length | Already Guessed
    validity_msg: string;
}

interface WordGuessProps {
    onGameIdChange?: (gameId: string | null) => void;
}

export const HumanWordGuess: React.FC<WordGuessProps> = ({ onGameIdChange }: WordGuessProps) => {
    const [gameState, setGameState] = useState<BackendResponse | null>(null);
    const [currentGuess, setCurrentGuess] = useState<string[]>([]);
    const [isGameOver, setIsGameOver] = useState(false);
    const isSubmittingGuessRef = useRef(false); // TODO REMOVE For dev (React Strict duplication)
    const { loading } = useLLMConfig();
    const [delayedKeyboard, setDelayedKeyboard] = useState(gameState?.keyboard ?? []);

    useEffect(() => {
        initializeGame();
    }, []);

    const initializeGame = async () => {
        try {
            const newGame = await startNewGame();
            onGameIdChange?.(newGame.game_id);
            setGameState(newGame);
            setIsGameOver(false);
        } catch (error) {
            console.error('Error starting new game:', error);
        }
    };

    useEffect(() => {
        if (!gameState) return;

        // No delay on keyboard initial display/default animation
        if (!gameState.guesses.length) {
            setDelayedKeyboard(gameState.keyboard)
        }

        // Delay keyboard with guess letter states until after guess validity populates
        const timer = setTimeout(() => {
            setDelayedKeyboard(gameState.keyboard);
        }, GRID_ROW_ANIM_TIME * 1000);

        return () => clearTimeout(timer);
    }, [gameState?.keyboard]);  

    const handleKeyClick = (letter: string) => {
        if (isGameOver || !gameState || gameState.game_status !== 'P') return;
        
        if (currentGuess.length < 5) {
            setCurrentGuess([...currentGuess, letter]);
        }
    };

    const handleBackspace = () => {
        if (isGameOver || !gameState || gameState.game_status !== 'P') return;
        
        if (currentGuess.length > 0) {
            setCurrentGuess(currentGuess.slice(0, -1));
        }
    };

    const handleSubmitGuess = async () => {

        if (isSubmittingGuessRef.current) return;

        if (!gameState || isGameOver || gameState.game_status !== 'P') return;

        try {
            isSubmittingGuessRef.current = true;

            const result = await makeGuess(gameState.game_id, currentGuess);

            setGameState(result);

            if (result.guess_validity === 'N' || result.guess_validity === 'L' || result.guess_validity === 'AG') {
                delayedToast(0, result.validity_msg, 'warn');
            } else {
                setCurrentGuess([]);
            }

            if (result.game_status !== 'P') {
                setIsGameOver(true);
                if (result.game_status === 'L') {
                    const msg = (
                        <div>
                            <div>The word was: {result.answer}</div>
                            <div>{result.game_response}</div>
                        </div>
                    )
                    delayedToast(1100, msg, 'warn', { autoClose: false });
                } else {
                    delayedToast(1100, result.game_response, 'info')
                }
            }

        } catch (error) {
            console.error('Error submitting guess:', error);
        } finally {
            isSubmittingGuessRef.current = false;
        }
    };

    // Keyboard event listener
    useEffect(() => {
        const handleKeyDown = (event: KeyboardEvent) => {
            if (!gameState || isGameOver || gameState.game_status !== 'P') return;

            if (event.key === 'Enter') {
                handleSubmitGuess();
            } else if (event.key === 'Backspace') {
                handleBackspace();
            } else if (/^[a-zA-Z]$/.test(event.key)) {
                handleKeyClick(event.key.toUpperCase());
            }
        };

        window.addEventListener('keydown', handleKeyDown);

        return () => {
            window.removeEventListener('keydown', handleKeyDown);
        };
    }, [gameState, currentGuess, isGameOver]);


    return (
        <div className="word-guess-container">
            {!loading && gameState ? (
                <>
                    <img 
                        src={humanIcon}
                        alt="Human Player"
                        title="Human Player"
                        style={{ width: '64px', height: '64px' }}
                    />
                    <div className="guess-grid">
                        {Array(6).fill(null).map((_, rowIndex) => (
                            <div key={rowIndex} className="guess-row">
                                {Array(5).fill(null).map((_, colIndex) => {
                                    const letter = gameState.guesses[rowIndex]?.[colIndex] || 
                                                 (rowIndex === gameState.guesses.length && colIndex < currentGuess.length
                                                  ? { value: currentGuess[colIndex], state: 'A' }
                                                  : { value: '', state: 'A' });

                                    const rowOffset  = rowIndex * 5;
                                    const index       = rowIndex * 5 + colIndex;
                                    const indexInRow  = index - rowOffset; 
                                    const delaySec   = (indexInRow * 0.18).toFixed(2);
                                    
                                    return (
                                        <div
                                            key={colIndex}
                                            className={`letter-box ${
                                                letter.state === 'P' ? 'correct' :
                                                letter.state === 'NT' ? 'present' :
                                                letter.state === 'N' ? 'absent' : ''
                                            }`}
                                            style={{ '--delay': `${delaySec}s` } as React.CSSProperties}
                                        >
                                            {letter.value}
                                        </div>
                                    );
                                })}
                            </div>
                        ))}
                    </div>

                    <div className="keyboard">
                        {/* First two rows from keyboard data */}
                        {delayedKeyboard.slice(0, 2).map((row, rowIndex) => (
                            <div key={rowIndex} className="keyboard-row">
                                {row.map((key, keyIndex) => (
                                    <button
                                        key={keyIndex}
                                        className={`key human ${
                                            key.state === 'P' ? 'correct' :
                                            key.state === 'NT' ? 'present' :
                                            key.state === 'N' ? 'absent' : ''
                                        }`}
                                        onClick={() => handleKeyClick(key.value)}
                                    >
                                        {key.value}
                                    </button>
                                ))}
                            </div>
                        ))}
                        
                        {/* Third row with backspace and enter buttons positioned correctly */}
                        <div className="keyboard-row special-row">
                            <button className="key human" onClick={handleSubmitGuess}>Enter</button>
                            {delayedKeyboard.slice(2, 3).map((row, rowIndex) => (
                                    <div key={rowIndex} className="keyboard-row">
                                        {row.map((key, keyIndex) => (
                                            <button
                                                key={keyIndex}
                                                className={`key human ${
                                                    key.state === 'P' ? 'correct' :
                                                    key.state === 'NT' ? 'present' :
                                                    key.state === 'N' ? 'absent' : ''
                                                }`}
                                                onClick={() => handleKeyClick(key.value)}
                                            >
                                                {key.value}
                                            </button>
                                        ))}
                                    </div>
                                ))}
                            <button className="key human" onClick={handleBackspace}>⌫</button>
                        </div>
                    </div>
                </>
            ) : (
                <PulseLoader 
                    color="#3a78f3"
                    loading={true}
                    size={15}
                    aria-label="loading-indicator"
                />
            )}
        </div>
    );
};
