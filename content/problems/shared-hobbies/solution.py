def shared_hobbies(first, second):
    known = set(first)
    shared = set()
    for hobby in second:
        if hobby in known:
            shared.add(hobby)
    return sorted(shared)
