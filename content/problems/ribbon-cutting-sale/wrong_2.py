def ribbon_cutting_sale(price):
    n = len(price) - 1
    left, money = n, 0
    while left:
        piece = max(range(1, left + 1), key=lambda i: price[i] / i)
        money += price[piece]
        left -= piece
    return money
