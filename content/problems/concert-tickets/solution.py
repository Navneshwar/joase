def concert_tickets(prices, offers):
    prices = sorted(prices)
    answer = []
    for offer in offers:
        place = bisect_right(prices, offer)
        # The ticket just before that place is the best one they can pay.
        answer.append(prices.pop(place - 1) if place else -1)
    return answer
