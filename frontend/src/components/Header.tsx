// Header.tsx
import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import '../assets/style/Header.css';
import '../assets/style/llm-config-modal.css';
import humanIcon from '../assets/icons/nerdy-512x512.png';
import robotIcon from '../assets/icons/robot-512x512.png';
import LLMConfigModal from './LLMConfigModal';
import { useLLMConfig } from '../context/LLMConfigContext';


export const Header = () => {
  const [isScrolled, setIsScrolled] = useState(false);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const { isBlocked } = useLLMConfig();

  useEffect(() => {
    const handleScroll = () => {
      setIsScrolled(window.scrollY > 0);
    };

    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  return (
    <header className={`header ${isScrolled ? 'scrolled' : ''}`}>
      <div className="header-content">
        <Link to="/" className="home-link">
          <img 
              src={humanIcon}
              alt="Human Player"
              title="Human Player"
              style={{ width: '25px', height: '25px' }}
          />
            vs.
          <img 
              src={robotIcon}
              alt="Robot Player"
              title="Robot Player"
              style={{ width: '25px', height: '25px' }}
          />
        </Link>
        <nav className="header-nav">
          <div className="dropdown">
            <button className="dropbtn">Games</button>
            <div className="dropdown-content">
              <Link to="/word-guess">Word Guess</Link>
            </div>
          </div>
          <button 
            className="config-button"
            onClick={() => setIsModalOpen(true)}
            disabled={isBlocked}
          >
            LLM Config
          </button>
          <a 
            href="https://github.com/joshmontoya/human_vs_ai"
            target="_blank" 
            rel="noopener noreferrer"
            className="nav-link"
          >
            Docs
          </a>
        </nav>
      </div>

      <LLMConfigModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
      />
    </header>
  );
};
