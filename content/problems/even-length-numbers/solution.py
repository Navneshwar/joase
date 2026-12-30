def even_length_numbers(numbers):
    return sum(len(str(number)) % 2 == 0 for number in numbers)
