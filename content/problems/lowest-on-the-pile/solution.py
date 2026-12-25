def lowest_on_the_pile(events):
    pile = []
    answers = []
    for event in events:
        if event == "pop":
            pile.pop()
        elif event == "low":
            answers.append(pile[-1][1])
        else:
            plate = int(event.split()[1])
            # Each plate also knows the lowest number from here down.
            pile.append((plate, min(plate, pile[-1][1]) if pile else plate))
    return answers
