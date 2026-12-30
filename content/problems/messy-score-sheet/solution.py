def messy_score_sheet(sheet):
    scores = []
    for entry in sheet:
        if entry == "+":
            scores.append(scores[-1] + scores[-2])
        elif entry == "D":
            scores.append(2 * scores[-1])
        elif entry == "C":
            scores.pop()
        else:
            scores.append(int(entry))
    return sum(scores)
