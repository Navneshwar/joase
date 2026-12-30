def own_phone_keyboard(text):
    pushes = 0
    # The most frequent letters get the first places.
    for i, count in enumerate(sorted(Counter(text).values(), reverse=True)):
        pushes += count * ((i + 1) // 8 + 1)
    return pushes
