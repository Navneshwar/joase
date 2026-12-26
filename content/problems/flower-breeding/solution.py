def flower_breeding(start, goal, known):
    left = set(known)
    queue = deque([(start, 0)])
    while queue:
        code, steps = queue.popleft()
        if code == goal:
            return steps
        for i in range(len(code)):
            for letter in "ACGT":
                other = code[:i] + letter + code[i + 1:]
                if other in left:
                    # Take it out at once, so no code is visited twice.
                    left.remove(other)
                    queue.append((other, steps + 1))
    return -1
