# Human Vs. AI

## About

Human Vs. AI is a project that pits human intelligence against generative artificial intelligence (LLMs) in thinking games. This project is currently under development.
At this time this is more of just a fun project for me that takes high-level LLM prompt-based techniques to guide a user's chosen LLM in playing game(s). For now the only game is a "Wordle"-type game. And not necessarily looking to monetize the app or scale LLM capabilities to beyond current design (tool calling, MCP, agentic frameworks, etc.).

## Features

- Human vs. AI word guessing game
- Configurable LLM settings
    - Compatible with local/open-source LLMs served via ollama (https://github.com/ollama/ollama)
    - Compatible with API-based closed-source models as well. Add secure API credentials in .env file (.env.example template provided).
- Fast setup
- Modular architecture for easy extension and customization

## Quick Start 

You need:
- Git
- Python 3.11+
- Node.js 18+ (includes npm)
- ollama and at least one open-source language model installed (optional, if wanting to use local models in addition to/instead of API-based models)
- uv:
    ```bash
    curl -LsSf https://astral.sh/uv/install.sh | sh
    echo 'export PATH="$HOME/.cargo/bin:$PATH"' >> ~/.zshrc
    source ~/.zshrc
    ```

1. Clone repo
```bash
git clone https://github.com/joshmontoya/human-vs-ai.git
cd human-vs-ai
```

2. ONE COMMAND does everything:
   • installs all Python + Node dependencies
   • creates SQLite DB + seeds words (from word_list.csv file included in project backend)
```bash
make
```

3. Configure LLM settings using .env.example and save as .env in backend.

4. Start both servers (backend + frontend) with one command
```bash
make run
```

5. (Optional, if still seeing errors in vscode) Select backend/.venv as Python interpreter.

## App Use/Gameplay

1. On app load, user is directed to limited home page. From here user can access the Word Guess game directly from button or header link. 

2. If not stored in localStorage (from previous session), user will be prompted to select an LLM configuration, which is accessible from header link.

3. Once configuration is confirmed, both "Human" and "AI (LLM)" game boards will populate. You can play 1 of 3 versions of gameplay: Human-only (simply click Hide AI Player button), AI-only (Hide Human Player), or VS. (click Start AI button then quickly Hide AI Player (so you don't see its guesses ;)). You can unhide players at any time by toggling the button.

4. If AI reasoning is enabled (in LLM Config), then under the AI game board a toggle will be available to see reasoning for each guess it makes.

5. If you want to reset and start a new game, click the 'New Game' button.

6. Game stats are stored in database within 'word_guess_games' table. To clear this table without having to reset db completely run:
```bash
make clear-games
```
***Dev/Backend only terminal gameplay (for testing without frontend/UI):
```bash
python -m backend.app.main_dev
# Follow console prompts
```

## Dev Testing
TBD

## Contributing

Contributions are welcome! Please read our [contributing guidelines](CONTRIBUTING.md) for more information.

## License | ![License](https://img.shields.io/badge/license-MIT-blue.svg)

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.


## Contact

Josh Montoya - @joshmontoya
Project Link: https://github.com/joshmontoya/human-vs-ai

## Word List reference file note & Special Thanks

backend/database/word_list.csv data pulled from very helpful github project:
https://github.com/steve-kasica/wordle-words/blob/master/wordle.csv

- If you would like to add/remove words from 'words' table and/or make a word valid/eligible vs. valid-only, make changes directly in the word_list.csv file then run:
```bash
make update-words
```
