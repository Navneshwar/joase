def even_steps_pieces(numbers):
    total = ending = 0
    for i in range(2, len(numbers)):
        if numbers[i] - numbers[i - 1] == numbers[i - 1] - numbers[i - 2]:
            # All pieces that ended one place earlier go on, and one new one starts.
            ending += 1
            total += ending
        else:
            ending = 0
    return total
