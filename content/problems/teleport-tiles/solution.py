def teleport_tiles(tiles):
    places = defaultdict(list)
    for i, number in enumerate(tiles):
        places[number].append(i)
    seen = {0}
    level, steps = [0], 0
    while True:
        after = []
        for i in level:
            if i == len(tiles) - 1:
                return steps
            for j in (i - 1, i + 1, *places[tiles[i]]):
                if 0 <= j < len(tiles) and j not in seen:
                    seen.add(j)
                    after.append(j)
            # Everybody with this number is reached now. Never look at the list again.
            places[tiles[i]].clear()
        level = after
        steps += 1
