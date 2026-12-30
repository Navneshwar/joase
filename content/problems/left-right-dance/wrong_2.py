def left_right_dance(steps):
    parts = balance = 0
    for step in steps:
        balance += 1 if step == "L" else -1
        # Cut as soon as it is possible.
        if balance >= 0:
            parts += 1
    return parts
