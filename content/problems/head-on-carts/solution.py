def head_on_carts(carts):
    left = []
    for cart in carts:
        alive = True
        # Only a cart rolling right can meet one rolling left.
        while alive and cart < 0 and left and left[-1] > 0:
            if left[-1] < -cart:
                left.pop()
            elif left[-1] == -cart:
                left.pop()
                alive = False
            else:
                alive = False
        if alive:
            left.append(cart)
    return left
