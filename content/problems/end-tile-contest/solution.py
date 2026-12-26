def end_tile_contest(tiles):
    if not tiles:
        return True
    margin = tiles[:]
    for left in range(len(tiles)-2,-1,-1):
        for right in range(left+1,len(tiles)):
            margin[right] = max(tiles[left]-margin[right],tiles[right]-margin[right-1])
    return margin[-1] >= 0
