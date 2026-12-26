def next_discount(prices):
    paid = prices[:]
    waiting = []
    for i, price in enumerate(prices):
        if waiting and prices[waiting[-1]] >= price:
            paid[waiting.pop()] -= price
        waiting.append(i)
    return paid
