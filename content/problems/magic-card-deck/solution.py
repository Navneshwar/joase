def magic_card_deck(cards):
    places = deque(range(len(cards)))
    pile = [0] * len(cards)
    for card in sorted(cards):
        # The next card comes from this place.
        pile[places.popleft()] = card
        if places:
            places.append(places.popleft())
    return pile
