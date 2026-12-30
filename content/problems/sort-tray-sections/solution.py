def sort_tray_sections(tiles):
    largest = -1
    sections = 0
    for end, tile in enumerate(tiles):
        largest = max(largest, tile)
        # This prefix contains exactly the values from 0 through end.
        if largest == end:
            sections += 1
    return sections
