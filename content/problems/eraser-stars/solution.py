def eraser_stars(text):
    kept = []
    for c in text:
        if c == "*":
            kept.pop()
        else:
            kept.append(c)
    return "".join(kept)
