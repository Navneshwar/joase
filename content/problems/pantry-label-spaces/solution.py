def pantry_label_spaces(label, words):
    allowed = set(words)
    memo = {len(label): [""]}

    def sentences(start):
        if start not in memo:
            answers = []
            for end in range(start + 1, min(len(label), start + 10) + 1):
                word = label[start:end]
                if word in allowed:
                    for rest in sentences(end):
                        answers.append(word + " " + rest if rest else word)
            memo[start] = answers
        return memo[start]

    return sentences(0)
