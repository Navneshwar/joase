def crossword_helper(steps):
    tree = {}

    def fits(node, pattern, i):
        if i == len(pattern):
            return "end" in node
        if pattern[i] != ".":
            return pattern[i] in node and fits(node[pattern[i]], pattern, i + 1)
        # A dot may be any letter, so try every branch.
        return all(fits(node[letter], pattern, i + 1) for letter in node if letter != "end")

    answers = []
    for action, text in steps:
        if action == "find":
            answers.append(fits(tree, text, 0))
        else:
            node = tree
            for letter in text:
                node = node.setdefault(letter, {})
            node["end"] = True
    return answers
