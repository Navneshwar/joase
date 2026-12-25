def sleeve_seams(log):
    opened = []
    for index, color in enumerate(log):
        if color.islower():
            opened.append(color)
        else:
            # A close needs the matching color on top.
            if not opened or opened[-1] != color.lower():
                return index
            opened.pop()
    # Unfinished work is reported just past the last event.
    return len(log) if opened else -1
