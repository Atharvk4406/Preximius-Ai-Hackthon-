import re

def analyze_text(text: str, operation: str = "full") -> dict:
    """
    Performs string manipulation and text analysis operations.
    Operations supported: 'full', 'stats', 'uppercase', 'lowercase', 'reverse', 'titlecase', 'slugify'.
    """
    if not isinstance(text, str):
        return {"error": "Input text must be a string."}

    if not text:
        return {
            "text": "",
            "operation": operation,
            "word_count": 0,
            "char_count": 0,
            "char_count_no_spaces": 0,
            "line_count": 0,
            "processed_text": ""
        }

    op = operation.lower().strip() if operation else "full"
    
    words = re.findall(r'\b\w+\b', text)
    word_count = len(words)
    char_count = len(text)
    char_count_no_spaces = len(re.sub(r'\s+', '', text))
    lines = text.splitlines()
    line_count = len(lines)
    avg_word_length = round(sum(len(w) for w in words) / word_count, 2) if word_count > 0 else 0

    processed_text = text
    if op == "uppercase":
        processed_text = text.upper()
    elif op == "lowercase":
        processed_text = text.lower()
    elif op == "reverse":
        processed_text = text[::-1]
    elif op == "titlecase":
        processed_text = text.title()
    elif op == "slugify":
        processed_text = re.sub(r'[\s\_]+', '-', re.sub(r'[^\w\s\-]', '', text.lower())).strip('-')

    return {
        "original_text": text,
        "operation": op,
        "processed_text": processed_text,
        "word_count": word_count,
        "char_count": char_count,
        "char_count_no_spaces": char_count_no_spaces,
        "line_count": line_count,
        "avg_word_length": avg_word_length,
        "summary": f"Words: {word_count} | Characters: {char_count} ({char_count_no_spaces} without spaces) | Lines: {line_count} | Avg word length: {avg_word_length}"
    }
