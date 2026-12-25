def gift_cards(cards, price):
    result, used = [], []

    def pay(start, rest):
        if rest == 0:
            result.append(used[:])
            return
        for i in range(start, len(cards)):
            # The same value at the same place gives the same selections.
            if i > start and cards[i] == cards[i - 1]:
                continue
            if cards[i] > rest:
                break
            used.append(cards[i])
            pay(i + 1, rest - cards[i])
            used.pop()

    pay(0, price)
    return result
