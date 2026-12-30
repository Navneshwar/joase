def third_book_free(prices):
    total = 0
    for i, price in enumerate(sorted(prices)):
        # In groups of three, the cheapest one is free.
        if i % 3 != 2:
            total += price
    return total
