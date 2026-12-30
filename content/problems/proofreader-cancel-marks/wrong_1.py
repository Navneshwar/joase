def proofreader_cancel_marks(text):
    kept = []
    for symbol in text:
        if symbol.isdigit():
            kept.pop(0)
        else:
            kept.append(symbol)
    return "".join(kept)
