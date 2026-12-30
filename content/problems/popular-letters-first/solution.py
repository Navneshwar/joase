def popular_letters_first(text):
    count = Counter(text)
    # A Counter keeps the order of the first appearance, and sorted does not change ties.
    order = sorted(count, key=lambda c: -count[c])
    return "".join(c * count[c] for c in order)
