def clear_half_the_shelf(books):
    gone = kinds = 0
    # The kinds with the most books first.
    for count in sorted(Counter(books).values(), reverse=True):
        gone += count
        kinds += 1
        if gone * 2 >= len(books):
            return kinds
