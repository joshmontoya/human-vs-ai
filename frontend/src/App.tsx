import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import { ToastContainer } from 'react-toastify';
import { WordGuessPage } from './pages/WordGuessPage';
import { Header } from './components/Header';
import { LLMConfigProvider } from './context/LLMConfigContext'; 
import './App.css';


export default function App() {


  return (
    <LLMConfigProvider>
      <Router>
        <div className="app">
          <Header />
          <Routes>
            <Route path="/" element={
                <div className='control-buttons'>
                  <Link to='/word-guess' className='control-row'>
                    <button>
                      Word Guess
                    </button>
                  </Link> 
                </div>
              } 
            />
            <Route path="/word-guess" element={<WordGuessPage />} />
            {/* Add other routes as needed */}
          </Routes>
          <ToastContainer />
        </div>
      </Router>
    </LLMConfigProvider>
  );
}
