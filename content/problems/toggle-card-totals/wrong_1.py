def toggle_card_totals(cards):
    available_bits = 0
    for card in cards:
        available_bits ^= card
    # Toggling one card with a given bit pairs each even choice with an odd one.
    return available_bits * (1 << (len(cards) - 1))
