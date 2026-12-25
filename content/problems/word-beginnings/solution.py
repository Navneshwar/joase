def word_beginnings(words, beginnings):
    root = {}
    for word in words:
        node = root
        for letter in word:
            # Words with the same beginning share the same way.
            node = node.setdefault(letter, {})
            node["count"] = node.get("count", 0) + 1

    def ask(text):
        node = root
        for letter in text:
            if letter not in node:
                return 0
            node = node[letter]
        return node["count"]

    return [ask(text) for text in beginnings]
