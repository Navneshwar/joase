def turned_book_shelf(numbers):
    # In a circle, a sorted list falls at most once.
    falls = sum(numbers[i - 1] > numbers[i] for i in range(1, len(numbers)))
    return falls <= 1
