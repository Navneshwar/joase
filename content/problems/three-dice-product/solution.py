def three_dice_product(numbers):
    numbers = sorted(numbers)
    # Two very negative numbers can also give a large product.
    return max(numbers[-1] * numbers[-2] * numbers[-3], numbers[0] * numbers[1] * numbers[-1])
