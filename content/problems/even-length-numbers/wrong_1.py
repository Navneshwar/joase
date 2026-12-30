def even_length_numbers(numbers):
    return sum(number % 2 == 0 for number in numbers)
