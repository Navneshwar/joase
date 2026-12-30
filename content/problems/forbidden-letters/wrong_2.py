def forbidden_letters(text, broken):
    for c in broken:
        text = text.replace(c, "", 1)
    return text
