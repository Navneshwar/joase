def quiet_strip(beats):
    current = 0
    longest = 1
    for beat in beats:
        if beat == 0:
            current += 1
            longest = max(longest, current)
        else:
            current = 0
    return longest
