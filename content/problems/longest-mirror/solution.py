def longest_mirror(text):
    best = ""
    for middle in range(len(text)):
        # A mirror has one letter or a gap in its middle.
        for left, right in ((middle, middle), (middle, middle + 1)):
            while left >= 0 and right < len(text) and text[left] == text[right]:
                left, right = left - 1, right + 1
            if right - left - 1 > len(best):
                best = text[left + 1:right]
    return best
