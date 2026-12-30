def guest_book_once(entries):
    return [x for i, x in enumerate(entries) if i == 0 or x != entries[i - 1]]
