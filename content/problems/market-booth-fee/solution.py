def market_booth_fee(prices, fee):
    empty, holding = 0, -inf
    for price in prices:
        empty, holding = max(empty, holding+price-fee), max(holding, empty-price)
    return empty
