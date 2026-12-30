def fewest_lamps_first(numbers):
    def lamps(number):
        count = 0
        while number:
            # This removes the last 1.
            number &= number - 1
            count += 1
        return count
    return sorted(numbers, key=lambda number: (lamps(number), number))
