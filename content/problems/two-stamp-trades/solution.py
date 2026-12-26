def two_stamp_trades(prices):
    # The most money you can have in each of the four situations.
    first_bought = second_bought = -inf
    first_sold = second_sold = 0
    for price in prices:
        first_bought = max(first_bought, -price)
        first_sold = max(first_sold, first_bought + price)
        second_bought = max(second_bought, first_sold - price)
        second_sold = max(second_sold, second_bought + price)
    return second_sold
