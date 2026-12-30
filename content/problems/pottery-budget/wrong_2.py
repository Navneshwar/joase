def pottery_budget(prices, budget):
    cheapest = next_cheapest = float("inf")
    for price in prices:
        if price < cheapest:
            cheapest, next_cheapest = price, cheapest
        elif cheapest < price < next_cheapest:
            next_cheapest = price
    cost = cheapest + next_cheapest
    return budget - cost if cost <= budget else budget
