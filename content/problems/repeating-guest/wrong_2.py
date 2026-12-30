def repeating_guest(visits):
    return next(a for a, b in zip(visits, visits[1:]) if a == b) if any(a == b for a, b in zip(visits, visits[1:])) else visits[0]
