def scattered_post_cards(cards, first):
    card_of = {card[0]: card for card in cards}
    # First walk: give every card its place in the copy.
    place = {}
    now = first
    while now is not None:
        place[now] = len(place)
        now = card_of[now][2]
    # Second walk: every mentioned card has a place by now.
    copy = []
    for card_id in place:
        _, text, _, friend = card_of[card_id]
        copy.append([text, None if friend is None else place[friend]])
    return copy
