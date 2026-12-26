def treasure_code_clues(code, guess):
    right = 0
    in_code, in_guess = Counter(), Counter()
    for a, b in zip(code, guess):
        if a == b:
            right += 1
        else:
            in_code[a] += 1
            in_guess[b] += 1
    # A digit can be matched only as often as both sides have it.
    misplaced = sum(min(in_code[d], in_guess[d]) for d in in_code)
    return [right, misplaced]
