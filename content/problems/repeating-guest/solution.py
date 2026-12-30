def repeating_guest(visits):
    seen = set()
    for guest in visits:
        # Only one guest can appear a second time.
        if guest in seen:
            return guest
        seen.add(guest)
