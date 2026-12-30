def locker_stickers(stickers):
    seen = set()
    for number in stickers:
        if number in seen:
            repeated = number
        seen.add(number)
    for number in range(1, len(stickers) + 1):
        if number not in seen:
            return [repeated, number]
