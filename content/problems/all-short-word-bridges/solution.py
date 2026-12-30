def all_short_word_bridges(begin, end, words):
    if begin == end:
        return []
    left = set(words) - {begin}
    # before[word] holds all words that lead to it on a shortest way.
    before = defaultdict(list)
    level = {begin}
    while level and end not in level:
        new = set()
        for old in sorted(level):
            for i in range(len(old)):
                for letter in "abcdefghijklmnopqrstuvwxyz":
                    other = old[:i] + letter + old[i + 1:]
                    if other in left:
                        new.add(other)
                        before[other].append(old)
        # Remove a word only after its whole level is done.
        left -= new
        level = new
    def ways(current):
        if current == begin:
            return [[begin]]
        return [way + [current] for old in before[current] for way in ways(old)]
    return ways(end)
