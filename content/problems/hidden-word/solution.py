def hidden_word(grid, word):
    height, width = len(grid), len(grid[0])
    used = set()

    def spell(y, x, i):
        if i == len(word):
            return True
        if not (0 <= y < height and 0 <= x < width) or (y, x) in used or grid[y][x] != word[i]:
            return False
        used.add((y, x))
        found = any(spell(a, b, i + 1) for a, b in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)))
        # Free the field again for other ways.
        used.remove((y, x))
        return found

    return any(spell(y, x, 0) for y in range(height) for x in range(width))
