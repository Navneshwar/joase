def first_even_winners(numbers, k):
    return sorted(x for x in numbers if x > 0 and x % 2 == 0)[:k]
