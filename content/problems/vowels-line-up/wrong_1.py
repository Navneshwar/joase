def vowels_line_up(text):
    vowels = "aeiou"
    # Sorted from large to small, so that pop gives the next smallest one.
    waiting = sorted((c for c in text if c in vowels), reverse=True)
    return "".join(waiting.pop() if c in vowels else c for c in text)
