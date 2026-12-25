def postcard_echo(marks):
    latest = {}
    best = len(marks) + 1
    for index, mark in enumerate(marks):
        if mark in latest:
            best = min(best, index - latest[mark])
        latest.setdefault(mark, index)
    return best if best <= len(marks) else 0
