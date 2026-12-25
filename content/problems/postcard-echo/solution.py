def postcard_echo(marks):
    latest = {}
    best = len(marks) + 1
    for index, mark in enumerate(marks):
        # Older copies cannot be closer than the latest one.
        if mark in latest:
            best = min(best, index - latest[mark])
        latest[mark] = index
    # The initial gap is larger than any real distance.
    return best if best <= len(marks) else 0
