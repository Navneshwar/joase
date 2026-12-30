def three_gift_cards(cards, price):
    cards = sorted(cards)
    for i in range(len(cards) - 2):
        left, right = i + 1, len(cards) - 1
        while left < right:
            total = cards[i] + cards[left] + cards[right]
            if total == price:
                return True
            if total < price:
                left += 1
            else:
                right -= 1
    return False
