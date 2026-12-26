def two_pile_queue(steps):
    arriving, serving = [], []
    answers = []
    for action, *plate in steps:
        if action == "push":
            arriving.append(plate[0])
            continue
        if action == "empty":
            answers.append(not arriving and not serving)
            continue
        if not serving:
            # Turning the pile over puts the oldest plate on top.
            while arriving:
                serving.append(arriving.pop())
        answers.append(serving[-1])
        if action == "pop":
            serving.pop()
    return answers
