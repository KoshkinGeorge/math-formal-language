import pymorphy3

def preprocess_text(text: str) -> str:
    """
    Очищает текст от пунктуации и приводит к нижнему регистру.
    Сохраняет количество токенов.
    """
    morph = pymorphy3.MorphAnalyzer()
    lines = text.split('\n')
    cleaned = []
    for line in lines:
        for token in line.split():
                parsed = morph.parse(token)
                if parsed:
                    cleaned.append(parsed[0].normal_form.lower())
        cleaned.append('\n')
    return ' '.join(cleaned)

# Укажите путь к вашему файлу
file_path = './raw/sentences.txt'

# 1. Читаем содержимое файла
with open(file_path, 'r', encoding='utf-8') as file:
    content = file.read()

# 2. Удаляем точки и запятые
cleaned_content = content.replace('.', '').replace(',', '')

morph = pymorphy3.MorphAnalyzer()
cleaned_content = preprocess_text(cleaned_content)

# 3. Перезаписываем файл очищенным текстом
with open(file_path, 'w', encoding='utf-8') as file:
    file.write(cleaned_content)

print("Файл успешно очищен от точек и запятых!")
