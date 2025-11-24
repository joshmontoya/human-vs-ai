# backend/app/services/word_guess/constants.py

# Maximum number of guesses allowed
NUM_GUESSES = 6

# Guess response types (validity)
GUESS_RESPONSES = {
    'V': 'Valid Guess',
    'N': 'Not a word in list',
    'L': '5-letter words only',
    'AG': 'Already guessed'
}

# Game win/loss responses to user based on number of attempts taken 
GAME_RESPONSES = {
    0: 'Better luck next time!',
    1: 'INCREDIBLE!!',
    2: 'Wow!',
    3: 'Great job!',
    4: 'Nice work',
    5: 'Not bad',
    6: 'Phew...'
}

# Maximum number of invalid or repeated words before cut off AI
FREAK_OUT_COUNT = 5
