def proofreader_cancel_marks(text):
    kept = []
    for symbol in text:
        if symbol.isdigit():
            kept.pop()
        else:
            kept.append(symbol)
    return "".join(kept)
