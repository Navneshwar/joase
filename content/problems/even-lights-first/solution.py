def even_lights_first(numbers):
    def lamps(number):
        count = 0
        while number:
            # The last bit is 1 or 0.
            count += number & 1
            number >>= 1
        return count
    return sorted(numbers, key=lambda number: (lamps(number) % 2, number))
