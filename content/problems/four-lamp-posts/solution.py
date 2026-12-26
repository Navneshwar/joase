def four_lamp_posts(steps):
    posts = Counter()
    answers = []
    for action, x, y in steps:
        if action == "add":
            posts[x, y] += 1
            continue
        total = 0
        # The opposite corner fixes the whole square.
        for (a, b), copies in list(posts.items()):
            if a != x and abs(a - x) == abs(b - y):
                total += copies * posts[a, y] * posts[x, b]
        answers.append(total)
    return answers
