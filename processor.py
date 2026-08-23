# process the given answers
import json
import random
from pathlib import Path

BASE_DIR = Path(__file__).parent
CATS = ['boys', 'girls', 'animals', 'objects', 'countries', 'food']

with open(BASE_DIR / "data" / "dictionary.json", encoding="utf-8") as f:
    dictionary: dict = json.load(f)
def get_random_word(letter:str, cat:str) -> str:
    return random.choice(dictionary[letter][cat])

def compare_words(word1:str, word2:str) -> int:
    if word1.strip() == word2.strip():
        return 5
    elif word1.strip() == "":
        return 0
    elif word1.strip() != word2.strip():
        return 10
    

def get_score(h_answers:dict, c_answers:dict):
    score = 0
    score = sum([compare_words(i,j) for i,j in zip(h_answers.values(), c_answers.values())])
    return score

def process_answer(data:dict):
    
    letter:str = data['letter']
    computer_answers:dict = {i:get_random_word(letter, i) for i in CATS}
    human_answers:dict = {i:data[i] for i in CATS}
    score:int = get_score(human_answers, computer_answers)
    
    print(f"{computer_answers=}")
    print(f"{human_answers=}")
    
    return {"score":score, "computer":computer_answers}


ARABIC_LETTERS = [
    "أ", "ب", "ت", "ث", "ج", "ح", "خ", "د", "ذ", "ر", "ز", "س", "ش",
    "ص", "ض", "ط", "ظ", "ع", "غ", "ف", "ق", "ك", "ل", "م", "ن", "هـ", "و", "ي",
]


def random_letter() -> str:
    return random.choice(ARABIC_LETTERS)


def score_multiplayer(all_answers: dict[str, dict]) -> dict:
    """
    Score all players against each other.
    Unique answer = 10 pts, duplicate = 5 pts each, empty = 0 pts.
    Returns scores dict and per-player category breakdown.
    """
    scores = {pid: 0 for pid in all_answers}
    breakdown = {pid: {} for pid in all_answers}

    for cat in CATS:
        groups: dict[str, list[str]] = {}
        for pid, answers in all_answers.items():
            word = answers.get(cat, "").strip()
            if not word:
                breakdown[pid][cat] = {"word": "", "points": 0, "type": "empty"}
                continue
            groups.setdefault(word, []).append(pid)

        for word, pids in groups.items():
            pts = 5 if len(pids) > 1 else 10
            kind = "duplicate" if len(pids) > 1 else "unique"
            for pid in pids:
                scores[pid] += pts
                breakdown[pid][cat] = {"word": word, "points": pts, "type": kind}

    return {"scores": scores, "breakdown": breakdown}