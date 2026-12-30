def swap_the_brackets_right(text):
    missing = depth = 0
    for c in text:
        depth += 1 if c == "[" else -1
        missing = max(missing, -depth)
    # Each swap repairs two brackets that close too early.
    return (missing + 1) // 2
