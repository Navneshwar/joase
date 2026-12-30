def only_single_coins(coins):
    return sum(coin for coin, times in Counter(coins).items() if times % 2 == 1)
