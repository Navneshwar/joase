def mobiles_that_turn(a, b):
    if not a or not b:
        return a is b
    # Compare the sides as they are, or swapped.
    return mobiles_that_turn(a.left, b.left) and mobiles_that_turn(a.right, b.right) or mobiles_that_turn(a.left, b.right) and mobiles_that_turn(a.right, b.left)
