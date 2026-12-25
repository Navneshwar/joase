def number_spiral(places):
    answer = []
    for y, x in places:
        ring = max(y, x)
        # Even rings end in the first column, odd ones in the first row.
        along, other = (y, x) if ring % 2 == 0 else (x, y)
        if along == ring:
            answer.append(ring * ring - other + 1)
        else:
            answer.append((ring - 1) ** 2 + along)
    return answer
