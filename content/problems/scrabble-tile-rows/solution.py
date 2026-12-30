def scrabble_tile_rows(tiles):
    count = Counter(tiles)
    def rows():
        total = 0
        # Try every different letter, not every tile.
        for letter in count:
            if count[letter]:
                count[letter] -= 1
                total += 1 + rows()
                count[letter] += 1
        return total
    return rows()
