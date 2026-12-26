def shorten_the_words(roots, note):
    out = []
    for word in note.split():
        out.append(next((root for root in roots if word.startswith(root)), word))
    return " ".join(out)
