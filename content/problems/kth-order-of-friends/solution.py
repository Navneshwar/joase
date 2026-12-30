def kth_order_of_friends(n, k):
    digits = [str(d) for d in range(1, n + 1)]
    k -= 1
    result = ""
    for left in range(n - 1, -1, -1):
        # Each first digit stands in front of left! numbers.
        i, k = divmod(k, math.factorial(left))
        result += digits.pop(i)
    return result
