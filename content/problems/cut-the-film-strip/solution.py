def cut_the_film_strip(scenes):
    last = {actor: i for i, actor in enumerate(scenes)}
    parts = []
    start = end = 0
    for i, actor in enumerate(scenes):
        end = max(end, last[actor])
        # Nobody from this part appears later.
        if i == end:
            parts.append(i - start + 1)
            start = i + 1
    return parts
