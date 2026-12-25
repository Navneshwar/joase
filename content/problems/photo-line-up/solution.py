def photo_line_up(people):
    result, line = [], []
    used = set()

    def place():
        if len(line) == len(people):
            result.append(line[:])
            return
        for person in people:
            if person not in used:
                used.add(person)
                line.append(person)
                place()
                line.pop()
                used.remove(person)

    place()
    return result
