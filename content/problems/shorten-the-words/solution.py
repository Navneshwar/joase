def shorten_the_words(roots, note):
    tree = {}
    for root in roots:
        node = tree
        for letter in root:
            node = node.setdefault(letter, {})
        node["end"] = True

    def shorten(word):
        node = tree
        for i, letter in enumerate(word):
            if letter not in node:
                return word
            node = node[letter]
            # The first end on the way is the shortest root.
            if "end" in node:
                return word[:i + 1]
        return word

    return " ".join(shorten(word) for word in note.split())
