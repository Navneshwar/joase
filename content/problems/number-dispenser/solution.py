def number_dispenser(steps):
    # Everything from fresh on was never taken.
    fresh = 1
    returned, inside = [], set()
    given = []
    for step in steps:
        if step[0] == "return":
            number = step[1]
            if number < fresh and number not in inside:
                inside.add(number)
                heappush(returned, number)
        elif returned:
            number = heappop(returned)
            inside.remove(number)
            given.append(number)
        else:
            given.append(fresh)
            fresh += 1
    return given
