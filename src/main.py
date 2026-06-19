import os
from lark import Lark
# from parser.transformers import TrigToLatex

def create_parser():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    number_path = os.path.join(current_dir, "parser", "grammar", "terminals.lark")

    with open(number_path, "r", encoding="utf-8") as f:
        number_grammar = f.read()
    
    return Lark(number_grammar, start='number', parser='earley')

def parse_trig(text):
    parser = create_parser()
    # transformer = TrigToLatex()
    
    try:
        tree = parser.parse(text)
        print(tree.pretty())
    except Exception as e:
        return f"Ошибка парсинга: {e}"
    
    # try:
    #     latex = transformer.transform(tree)
    #     return latex
    # except Exception as e:
    #     return f"Ошибка трансформера: {e}"

# Точка входа
if __name__ == "__main__":
    test_phrases = [
        "пять",
        "семнадцать",
        "сорок два",
        "триста",
        "плюс сто семь",
        "семьсот девяносто четыре",
        "пятьдесят три миллион восемь",
        "семьдесят три целый тысяча двести три десятитысячный",
        "минус четыреста тридцать пять миллион девятьсот тридцать тысяча шестьдесят один"
    ]
    
    for phrase in test_phrases:
        result = parse_trig(phrase)
        print(f"{phrase:40} → {result}")