def no_letter_twice_banner(parts):
    def longest(i, used):
        if i == len(parts):
            return len(used)
        best = longest(i + 1, used)
        letters = set(parts[i])
        # Use the word only if all its letters are new and different.
        if len(letters) == len(parts[i]) and not letters & used:
            best = max(best, longest(i + 1, used | letters))
        return best
    return longest(0, set())
