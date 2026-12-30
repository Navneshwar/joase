def still_to_buy(wanted, basket):
    # A set answers "is it in there?" in one step.
    bought = set(basket)
    return [product for product in wanted if product not in bought]
