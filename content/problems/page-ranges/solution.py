def page_ranges(pages):
    ranges = []
    start = 0
    for i in range(len(pages)):
        # A run ends at the last page, or where the next number is missing.
        if i == len(pages) - 1 or pages[i + 1] != pages[i] + 1:
            first, last = pages[start], pages[i]
            ranges.append(str(first) if first == last else f"{first}-{last}")
            start = i + 1
    return ranges
