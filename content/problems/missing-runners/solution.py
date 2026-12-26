def missing_runners(scans):
    marks = scans[:]
    for number in scans:
        # A minus sign at place number - 1 means: this runner was seen.
        marks[number - 1] = -abs(marks[number - 1])
    return [i + 1 for i, mark in enumerate(marks) if mark > 0]
