def popular_letters_first(text):
    return "".join(sorted(text, key=lambda c: -text.count(c)))
