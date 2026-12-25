def word_steps(start, goal, words):
    known = set(words)
    if goal not in known:
        return 0
    row, length = [start], 0
    known.discard(start)
    while row:
        if goal in row:
            return length
        following = []
        for word in row:
            for i in range(len(word)):
                for letter in "abcdefghijklmnopqrstuvwxyz":
                    other = word[:i] + letter + word[i + 1:]
                    if other in known:
                        known.remove(other)
                        following.append(other)
        row, length = following, length + 1
    return 0
