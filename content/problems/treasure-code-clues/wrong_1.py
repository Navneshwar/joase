def treasure_code_clues(code, guess):
    right = sum(a == b for a, b in zip(code, guess))
    misplaced = sum(a != b and b in code for a, b in zip(code, guess))
    return [right, misplaced]
