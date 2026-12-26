def shared_hobbies(first, second):
    known = set(first)
    return sorted(hobby for hobby in second if hobby in known)
