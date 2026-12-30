def guest_list_first(people, vip):
    place = {number: i for i, number in enumerate(vip)}
    # Numbers without a place come last and are sorted by their value.
    return sorted(people, key=lambda number: (place.get(number, len(vip)), number))
