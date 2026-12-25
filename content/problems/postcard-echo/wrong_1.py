def postcard_echo(marks):
    latest = {}
    best = len(marks) + 1
    for index, mark in enumerate(marks):
        if mark in latest:
            best = min(best, index - latest[mark] - 1)
        latest[mark] = index
    return best if best <= len(marks) else 0
