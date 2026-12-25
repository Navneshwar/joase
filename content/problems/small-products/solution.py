def small_products(numbers, k):
    if k <= 1:
        return 0
    product, left, count = 1, 0, 0
    for right, number in enumerate(numbers):
        product *= number
        while product >= k:
            product //= numbers[left]
            left += 1
        count += right - left + 1
    return count
