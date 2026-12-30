def pottery_price_podium(prices):
    leaders = []
    for price in prices:
        if price not in leaders:
            leaders.append(price)
            leaders.sort(reverse=True)
            if len(leaders) > 3:
                leaders.pop()
    return leaders[2] if len(leaders) == 3 else leaders[0]
