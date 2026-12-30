def guest_book_once(entries):
    seen = set()
    guests = []
    for number in entries:
        if number not in seen:
            seen.add(number)
            guests.append(number)
    return guests
