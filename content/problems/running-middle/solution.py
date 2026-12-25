def running_middle(numbers):
    low, high = [], []  # the lower half (negative) and the upper half
    notes = []
    for number in numbers:
        heappush(low, -number)
        heappush(high, -heappop(low))
        if len(high) > len(low):
            heappush(low, -heappop(high))
        if len(low) > len(high):
            notes.append(float(-low[0]))
        else:
            notes.append((high[0] - low[0]) / 2)
    return notes
