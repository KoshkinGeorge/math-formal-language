import sys
import re
import pymorphy3
from lark import Lark
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from typing import List, Tuple
from tqdm import tqdm

# ---------- Функции из условия ----------
def find_non_overlapping_blocks(tokens, parser, start=0, end=None):
    """Рекурсивно ищет блоки в порядке убывания длины."""
    if end is None:
        end = len(tokens)
    if start >= end:
        return []

    for length in range(end - start, 0, -1):
        for i in range(start, end - length + 1):
            j = i + length
            sub = ' '.join(tokens[i:j])
            try:
                parser.parse(sub)
                left = find_non_overlapping_blocks(tokens, parser, start, i)
                right = find_non_overlapping_blocks(tokens, parser, j, end)
                return left + [(i, j)] + right
            except Exception:
                continue
    return []

def preprocess_text(text: str) -> str:
    """
    Очищает текст от пунктуации и приводит к нижнему регистру.
    Сохраняет количество токенов.
    """
    morph = pymorphy3.MorphAnalyzer()
    tokens = text.split()
    cleaned = []
    for token in tokens:
            parsed = morph.parse(token)
            if parsed:
                cleaned.append(parsed[0].normal_form.lower())
    return ' '.join(cleaned)

# ---------- Вспомогательные функции для работы с TXT ----------
def split_sentences(text: str) -> List[str]:
    """Разбивает текст на предложения по точкам, вопросительным и восклицательным знакам."""
    # Разбиваем по ". " или "? " или "! " или переносам строк
    sentences = text.split('\n')
    return [s.strip() for s in sentences if s.strip()]

def extract_true_mask_and_clean_text(sentence: str) -> Tuple[str, List[int]]:
    """
    Извлекает истинную маску из предложения с тегами <$> ... </$> или <$> ... <$>.
    Теги могут быть парными или одиночными (переключатели).
    Возвращает очищенный текст без тегов и список битов (1 – внутри блока).
    """
    tokens = sentence.split()
    clean_tokens = []
    mask = []
    inside = False
    for token in tokens:
        if token == "<$>":
            inside = not inside  # переключаем состояние
            continue  # тег не попадает в очищенный текст
        # Если есть закрывающий тег, но он может быть и </$> – обработаем оба варианта
        if token == "</$>":
            inside = False
            continue
        clean_tokens.append(token)
        mask.append(1 if inside else 0)
    # Если остались открытые блоки (непарные теги), игнорируем
    return ' '.join(clean_tokens), mask

def predict_mask(text: str, parser) -> List[int]:
    """
    Предсказывает маску для очищенного текста (без тегов).
    Использует find_non_overlapping_blocks.
    """
    tokens = text.split()
    mask = [0] * len(tokens)
    try:
        blocks = find_non_overlapping_blocks(tokens, parser)
        for start, end in blocks:
            for i in range(start, end):
                mask[i] = 1
    except Exception:
        # В случае ошибки считаем, что блоков нет
        pass
    return mask

def evaluate_dataset(txt_path: str, parser) -> dict:
    """
    Оценивает качество выделения блоков на TXT-файле с тегами <$>.
    """
    with open(txt_path, 'r', encoding='utf-8') as f:
        full_text = f.read()

    sentences = split_sentences(full_text)
    y_true_all = []
    y_pred_all = []
    failed_count = 0

    for idx, sentence in enumerate(tqdm(sentences[50:100])):
        # Извлекаем истинную маску и очищенный текст
        clean_text, true_mask = extract_true_mask_and_clean_text(sentence)
        tokens = clean_text.split()

        # Проверка соответствия длины маски числу токенов после предобработки
        if len(true_mask) != len(tokens):
            print(f"Предупреждение: длина маски ({len(true_mask)}) не совпадает с числом токенов ({len(tokens)}) в предложении {idx+1} после предобработки")
            # Обрезаем до минимальной длины
            min_len = min(len(true_mask), len(tokens))
            true_mask = true_mask[:min_len]
            clean_text = ' '.join(tokens[:min_len])

        # Получаем предсказанную маску
        pred_mask = predict_mask(clean_text, parser)

        # Убеждаемся, что длины равны
        if len(pred_mask) != len(true_mask):
            min_len = min(len(pred_mask), len(true_mask))
            true_mask = true_mask[:min_len]
            pred_mask = pred_mask[:min_len]

        y_true_all.extend(true_mask)
        y_pred_all.extend(pred_mask)

    # Вычисляем метрики
    metrics = {
        'accuracy': accuracy_score(y_true_all, y_pred_all),
        'precision': precision_score(y_true_all, y_pred_all, zero_division=0),
        'recall': recall_score(y_true_all, y_pred_all, zero_division=0),
        'f1': f1_score(y_true_all, y_pred_all, zero_division=0),
        'total_tokens': len(y_true_all),
        'failed_sentences': failed_count
    }
    return metrics

# ---------- Главная функция ----------
def main():
    if len(sys.argv) < 2:
        print("Использование: python evaluate_blocks.py <путь_к_файлу.txt>")
        sys.exit(1)

    txt_path = sys.argv[1]

    # Инициализация парсера (грамматика в grammar/math.lark)
    try:
        parser = Lark.open('./src/parser/grammar/math.lark', parser='earley')
        # Можно заменить на LALR, если грамматика однозначна
    except Exception as e:
        print(f"Ошибка загрузки грамматики: {e}")
        sys.exit(1)

    print("Оценка датасета...")
    metrics = evaluate_dataset(txt_path, parser)

    print("\nРезультаты оценки:")
    print(f"  Токенов всего: {metrics['total_tokens']}")
    print(f"  Accuracy:  {metrics['accuracy']:.4f}")
    print(f"  Precision: {metrics['precision']:.4f}")
    print(f"  Recall:    {metrics['recall']:.4f}")
    print(f"  F1-score:  {metrics['f1']:.4f}")

if __name__ == "__main__":
    main()