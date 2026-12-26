def vowels_swap_seats(text):
    row = list(text)
    left, right = 0, len(row) - 1
    while left < right:
        if row[left] not in "aeiouAEIOU":
            left += 1
        elif row[right] not in "aeiouAEIOU":
            right -= 1
        else:
            row[left], row[right] = row[right], row[left]
            left += 1
            right -= 1
    return "".join(row)
