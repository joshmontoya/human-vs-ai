import { useState, useEffect, useRef } from 'react';
import '../style/word-guess.css';
import robotIcon from '../../../assets/icons/robot-512x512.png';
import { PulseLoader } from 'react-spinners';
import { GRID_ROW_ANIM_TIME, delayedToast } from '../../../utils/helpers';
import 'react-toastify/dist/ReactToastify.css';
import { useLLMConfig } from '../../../context/LLMConfigContext';
import type { LLMConfig } from '../../../services/llmConfigService';
import { initializeLLMWordGuess, getLLMGuess } from '../services/llmWordGuessService';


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
    game_status: 'I' | 'P' | 'W' | 'L'; // Initialized | Playing | Won | Lost
    game_response: string;
    answer: string;
    guess_validity: 'V' | 'N' | 'L' | 'AG'; // Valid | Not word in list | Invalid length | Already Guessed
    validity_msg: string;
    llm_reasoning_history: string[];
    llm_final_response: string;
}

interface WordGuessProps {
    gameId: string | null;
    isShowing: boolean;
}

export const LLMWordGuess: React.FC<WordGuessProps> = ({ gameId, isShowing }) => {
    const [isLLMConfig, setIsLLMConfig] = useState(false);
    const [isPlaying, setIsPlaying] = useState(false);
    const [isStopped, setIsStopped] = useState(false);
    const [gameState, setGameState] = useState<BackendResponse | null>(null);
    const [currentGuess, setCurrentGuess] = useState<string | null>(null); // TODO Deprecate?
    const [currentGuessIndex, setCurrentGuessIndex] = useState<number | null>(null);
    const [isThinking, setIsThinking] = useState(false);
    const [delayedKeyboard, setDelayedKeyboard] = useState(gameState?.keyboard ?? []);
    const [reasoningHistory, setReasoningHistory] = useState<string[]>([]);
    const [showReasoningBtn, setShowReasoningBtn] = useState(false);
    const [showReasoningBox, setShowReasoningBox] = useState(false);
    const [showDelayedFinalResponse, setShowDelayedFinalResponse]  = useState(false);

    const { config, setIsBlocked } = useLLMConfig();

    // Use ref to track play state
    const isPlayingRef = useRef(false);
    // Track show/hide notifications
    const isToastShowingRef = useRef(isShowing);
    // Delay state vars for populating LLM guess & moving onto next guess
    const [rawGuessVisible, setRawGuessVisible] = useState(false);

    useEffect(() => {
        // Only initialize if game ID created and LLM config provided
        if (gameId && config) {
            console.log('Initializing LLM gameplay with page game ID and LLM config');
            initializeGame(gameId, config);
        }
    }, [gameId, config]);

    useEffect(() => {
        // Hide LLM gameplay toast notifications if LLM not shown
        isToastShowingRef.current = isShowing;
    }, [isShowing]);

    useEffect(() => {
        // Show LLM original ("raw") guess before displaying validity/letter states
        if (!currentGuess || currentGuessIndex === null) return;

        setRawGuessVisible(true);
        const visibility_ms = gameState?.guess_validity === 'V' ? 1500 : 2500;
        
        const timer = setTimeout(() => { 
            setRawGuessVisible(false)
        }, visibility_ms); // Show guess for 1.5s on valid guess, 2.5s for invalid

        return () => {
            clearTimeout(timer);
        };
    }, [currentGuess, currentGuessIndex]);

    useEffect(() => {
        // Dynamic letter-state keyboard display hook
        if (!gameState) return;

        if (!isPlaying) {
            setDelayedKeyboard(gameState.keyboard);
        } else {
            const timer = setTimeout(() => {
                setDelayedKeyboard(gameState.keyboard);
            }, GRID_ROW_ANIM_TIME * 2500); // Allow delay for guess and validity display

            return () => clearTimeout(timer);
        }

    }, [gameState?.keyboard]);

    useEffect(() => {
        // LLM reasoning/response box update (store responses associated with each valid or invalid guess)
        // Set delayed final response
        if (
            gameState &&
            gameState.llm_reasoning_history && 
            gameState.llm_reasoning_history.length
        ) {
            setReasoningHistory(gameState.llm_reasoning_history)
            setShowReasoningBtn(true);
        }
    }, [gameState?.llm_reasoning_history]);

    useEffect(() => {
        // Set delayed LLM final response
        if (gameState && gameState.llm_final_response) {
            const timer = setTimeout(() => {
                setShowDelayedFinalResponse(true);
            }, GRID_ROW_ANIM_TIME * 3500); // Allow delay for guess and validity display
            
            return () => clearTimeout(timer);
        }
    }, [gameState?.llm_final_response]);


    const initializeGame = async (gameId: string, llmConfig: LLMConfig) => {
        
        try {
            const newGame = await initializeLLMWordGuess(
                gameId, llmConfig
            );
            console.log('Checking LLM configuration status...');
            if (llmConfig.provider) {
                setIsLLMConfig(true);
                console.log('AI gameplay initialized. LLM configuration confirmed.');
            } else {
                setIsLLMConfig(false);
                console.log('AI gameplay initialized. LLM configuration not found.');
                alert('Please configure LLM model and provider');
            }
            newGame.game_status = 'I';
            setGameState(newGame);
        } catch (error) {
            console.error('Error initializing AI gameplay:', error);
            alert('Failed to initialize AI play. Please try again.');
            isPlayingRef.current = false;
            setIsPlaying(false);
        }
    };

    const startAIPlay = () => {
        setIsBlocked(true);
        isPlayingRef.current = true;
        setIsPlaying(true);
        setIsStopped(false);
        console.log('Starting AI gameplay. Scheduling first guess...');
        handleMakeGuess();
    };

    const stopAIPlay = () => {
        console.log('Stopping AI gameplay...');
        isPlayingRef.current = false;
        setIsStopped(true);
    };

    const handleMakeGuess = async () => {

        if (!gameState || !isPlayingRef.current) return;

        try {
            setIsThinking(true);

            const result = await getLLMGuess(gameState.game_id);
            console.log('Backend Results: ', result);
            setGameState(result);

            if (result.last_guess) {

                setCurrentGuess(result.last_guess);

                if (result.guess_validity === 'N' || result.guess_validity === 'L' ||
                    result.guess_validity === 'AG'
                ){
                    setCurrentGuessIndex(result.guesses.length);
                    if (isToastShowingRef.current) {
                        delayedToast(1000, result.validity_msg, 'warn', { autoClose: 1000 })
                    }
                } else {
                    setCurrentGuessIndex(result.guesses.length - 1);
                }
            }

            if (result.game_status !== 'P') {
                if (isToastShowingRef.current) {
                    if (result.game_status === 'L') {
                        const msg = (
                            <div>
                                <div>The word was: {result.answer}</div>
                                <div>{result.game_response}</div>
                            </div>
                        )
                        delayedToast(2500, msg, 'warn', { autoClose: false });
                    } else {
                        delayedToast(2500, result.game_response, 'info')
                    }
                }

                if (result.game_status === 'L') {
                    console.log('Game lost. AI gameplay stopped.')
                } else {
                    console.log('Game won. AI gameplay stopped.')
                }
                isPlayingRef.current = false;
                setIsPlaying(false);
                return;
            }

            // Continue playing if game is still active
            if (isPlayingRef.current) {
                console.log('Game in progress, scheduling next AI guess...');
                const timeoutId = setTimeout(() => {
                    if (isPlayingRef.current) {  // Double-check before making next guess
                        console.log('Making next AI guess...');
                        handleMakeGuess();
                    } else {
                        console.log('Play stopped during AI processing');
                    }
                }, GRID_ROW_ANIM_TIME * 3000); // Delay for guess and guess confirmation display before making next guess

                // Clean up timeout if component unmounts or play stops
                return () => {
                    console.log('Clearing timeout');
                    clearTimeout(timeoutId);
                };
            } else {
                console.log('Not scheduling next guess - gameplay stopped');
            }

        } catch (error) {
            console.error('Error getting AI guess:', error);
            setIsPlaying(false);
        } finally {
            setIsThinking(false);
        }
    };

        return (
            <div className="word-guess-container">
                {gameState?.game_status == 'I' && !isLLMConfig && <div className="thinking">Please configure LLM</div>}
                {gameState && isLLMConfig ? (
                    <>
                            <div className='control-row'>
                                <div
                                    className='control-button-flexbox'
                                    style={{ marginRight: '0.5rem' }}
                                >
                                    <button
                                        onClick={startAIPlay}
                                        disabled={ gameState.game_status != 'I' && !isStopped}
                                        className='control-button start'
                                    >
                                        Start AI
                                    </button>
                                </div>
                                <img 
                                    src={robotIcon} 
                                    alt="LLM Player" 
                                    title={`${config.provider} - ${config.model}`}
                                    style={{ width: '64px', height: '64px' }} 
                                />
                                <div
                                    className='control-button-flexbox'
                                    style={{ marginLeft: '0.5rem' }}
                                >
                                    <button 
                                        onClick={stopAIPlay}
                                        disabled={!gameState || !isPlaying || isStopped}
                                        className='control-button stop'
                                        style={{ backgroundColor: 'transparent' }}
                                    >
                                        Stop AI
                                    </button>
                                </div>
                            </div>
                        
                        {isThinking && <div className="thinking">AI is thinking...</div>}
                    
                        <div className="guess-grid">
                            {Array(6).fill(null).map((_, rowIndex) => (
                                <div key={rowIndex} className="guess-row">
                                    {rowIndex === currentGuessIndex && rawGuessVisible ? (
                                        Array(5).fill(null).map((_, colIndex) => {
                                            const delaySec = (colIndex * 0.18).toFixed(2);
                                            const letter = currentGuess?.[colIndex];
                                            return (
                                                <div
                                                    key={colIndex}
                                                    className="letter-box raw"
                                                    style={{ '--delay': `${delaySec}s` } as React.CSSProperties}
                                                >
                                                    {letter}
                                                </div>
                                            );
                                        })
                                    ) : (
                                        Array(5).fill(null).map((_, colIndex) => {
                                            const delaySec = (colIndex * 0.18).toFixed(2);
                                            const key = gameState?.guesses[rowIndex]?.[colIndex] ?? { value: '', state: 'A' };
                                            return (
                                                <div
                                                    key={colIndex}
                                                    className={`letter-box ${key.state === 'P' ? 'correct' : key.state === 'NT' ? 'present' : key.state === 'N' ? 'absent' : ''}`}
                                                    style={{ '--delay': `${delaySec}s` } as React.CSSProperties}
                                                >
                                                    {key.value}
                                                </div>
                                            );
                                        })
                                    )}
                                </div>
                            ))}
                        </div>

                        <div className="keyboard">
                            {delayedKeyboard.map((row, rowIndex) => (
                                <div key={rowIndex} className="keyboard-row">
                                    {row.map((key, keyIndex) => (
                                        <div
                                            key={keyIndex}
                                            className={`key ai ${
                                                key.state === 'P' ? 'correct' :
                                                key.state === 'NT' ? 'present' :
                                                key.state === 'N' ? 'absent' : ''
                                            }`}
                                        >
                                            {key.value}
                                        </div>
                                    ))}
                                </div>
                            ))}
                        </div>

                        <div className="control-buttons">
                            {/* <div className='control-row'>
                                <div style={{ marginBottom: '10px', fontSize: '12px', color: '#666' }}>
                                    Game Status: {gameState?.game_status ? gameState.game_status : 'N/A'}, 
                                        Is Playing: {isPlaying ? 'Yes' : 'No'}
                                </div>
                            </div> */}
                            {showReasoningBtn && (
                                <div className='control-row'>
                                    <button
                                        onClick={() => setShowReasoningBox(prev => !prev)}
                                    >
                                        {showReasoningBox ? 'Hide AI Reasoning' : 'Show AI Reasoning'}
                                    </button>    
                                </div>
                            )}
                        </div>
                        <div 
                            className="llm-reasoning"
                            style={{ display: showReasoningBox ? 'block' : 'none' }}
                        >
                            <h2>AI Reasoning</h2>
                            <ul>
                            {reasoningHistory.map((s, i) => (
                                <li key={i}>{s}</li>
                            ))}
                            </ul>
                            {showDelayedFinalResponse && (
                                <>
                                    <h2>AI Final Response:</h2>
                                    <ul>{gameState.llm_final_response}</ul>
                                </>
                            )}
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
