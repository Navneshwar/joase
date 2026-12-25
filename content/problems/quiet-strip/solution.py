def quiet_strip(beats):
    current = longest = 0
    for beat in beats:
        if beat == 0:
            current += 1
            # The longest stretch might end at the last square.
            longest = max(longest, current)
        else:
            # A noisy square breaks the stretch.
            current = 0
    return longest
