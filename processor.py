# process the given answers
# Load the dictionary.json file
import json
import random

CATS = ['boys', 'girls', 'animals', 'objects', 'countries', 'food']
with open("data/dictionary.json", encoding="utf-8") as f:
    dictionary:dict = json.load(f)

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
#     return {
#   "score": 45,
#   "computer": {
#     "boys": "أحمد",
#     "girls": "أمل",
#     "animal": "أسد",
#     "object": "أنبوب",
#     "country": "ألمانيا",
#     "food": "أفوكادو"
#   }
# }