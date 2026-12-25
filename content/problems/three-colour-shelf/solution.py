def three_colour_shelf(books):
    low, i, high = 0, 0, len(books) - 1
    while i <= high:
        if books[i] == 0:
            books[low], books[i] = books[i], books[low]
            low += 1
            i += 1
        elif books[i] == 2:
            # The book that comes back is unknown, so stay here.
            books[high], books[i] = books[i], books[high]
            high -= 1
        else:
            i += 1
    return books
