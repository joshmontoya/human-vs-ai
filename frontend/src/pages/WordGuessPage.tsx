import { useState, useRef } from 'react';
import { HumanWordGuess } from '../features/wordGuess/components/HumanWordGuess';
import { LLMWordGuess } from '../features/wordGuess/components/LLMWordGuess';
import { useLLMConfig } from '../context/LLMConfigContext';


export const WordGuessPage = () => {
  const [gameId, setGameId] = useState<string | null>(null);
  const [showHuman, setShowHuman] = useState(true);
  const [showLLM, setShowLLM] = useState(true);
  const HumanPlayerButtonRef = useRef<HTMLButtonElement>(null);
  const LLMPlayerButtonRef = useRef<HTMLButtonElement>(null);

  const { loading } = useLLMConfig();

  return (
    <div className="app">
      <h1 className="game-title">Word Guess</h1>
      {!loading && <div className="control-buttons">
        <div className="control-row">
          <button 
            ref={HumanPlayerButtonRef}
            onClick={() => {
              setShowHuman(!showHuman);
              if (HumanPlayerButtonRef.current) {
                HumanPlayerButtonRef.current.blur();
              }
            }}
            disabled={!gameId}
          >
            {showHuman ? 'Hide' : 'Show'} Human Player
          </button>
          <button 
            onClick={() => window.location.reload()}
            className="control-button new-game"
          >
            New Game
          </button>
          <button 
            ref={LLMPlayerButtonRef}
            onClick={() => {
              setShowLLM(!showLLM);
              if (LLMPlayerButtonRef.current) {
                LLMPlayerButtonRef.current.blur();
              }
            }}
            disabled={!gameId}
          >
            {showLLM ? 'Hide' : 'Show'} AI Player
          </button>
        </div>
        {showLLM && <div className='control-row'>
          
        </div>}
      </div>}
      <div className="game-container">
        <div className="game-section" style={{ display: showHuman ? 'block' : 'none' }}>
          <HumanWordGuess onGameIdChange={setGameId} />
        </div>
        <div className="game-section" style={{ display: showLLM ? 'block' : 'none' }}>
          <LLMWordGuess gameId={gameId} isShowing={showLLM} />
        </div>
      </div>
    </div>
  );
};
