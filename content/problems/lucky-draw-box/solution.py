def lucky_draw_box(steps):
    row, place = [], {}
    answers = []
    for action, x in steps:
        if action == "draw":
            answers.append(row[x])
        elif action == "put":
            answers.append(x not in place)
            if x not in place:
                place[x] = len(row)
                row.append(x)
        else:
            answers.append(x in place)
            if x in place:
                # Fill the gap with the last number, so nothing else moves.
                gap, last = place[x], row[-1]
                row[gap] = last
                place[last] = gap
                row.pop()
                del place[x]
    return answers
