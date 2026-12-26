def flower_breeding(start, goal, known):
    return sum(a != b for a, b in zip(start, goal)) if goal in known or start == goal else -1
