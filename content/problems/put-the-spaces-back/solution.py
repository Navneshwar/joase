def put_the_spaces_back(text, places):
    parts = []
    start = 0
    for place in places:
        parts.append(text[start:place])
        start = place
    # The rest behind the last space.
    parts.append(text[start:])
    return " ".join(parts)
