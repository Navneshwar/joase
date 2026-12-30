def fix_the_bracket_note(text):
    def correct(part):
        depth = 0
        for c in part:
            depth += (c == "(") - (c == ")")
            if depth < 0:
                return False
        return depth == 0
    level = {text}
    while True:
        good = [part for part in sorted(level) if correct(part)]
        # The first level with a correct text has the fewest removals.
        if good:
            return good[:1]
        level = {part[:i] + part[i + 1:] for part in level for i in range(len(part)) if part[i] in "()"}
