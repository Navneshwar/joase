def stencil_letter_stock(text, missing):
    unavailable = set(missing)
    return sum(unavailable.isdisjoint(word) for word in text.split())
