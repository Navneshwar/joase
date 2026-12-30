def still_to_buy(wanted, basket):
    return sorted(set(wanted) - set(basket))
