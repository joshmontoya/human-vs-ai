# backend/temp_word_generator.py
import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def word_list_generator() -> list[str]:
    """
    Extracts all available words from word_list file.
        
    Returns:
        list: A list containing the words.
    """
    
    words_df = pd.read_csv(os.path.join(BASE_DIR, 'word_list.csv'))
    word_list = words_df['word'].tolist()

    return word_list


def answer_ind_list_generator() -> list[bool]:
    """
    Extracts potential answer words from word_list file.
        
    Returns:
        list: A list containing boolean indicator whether potential answer or not.
    """

    words_df = pd.read_csv(os.path.join(BASE_DIR, 'word_list.csv'))
    answer_flags = [elig for elig in words_df['elig']]
        
    return answer_flags
