def odd_house_parades(houses, k):
    def at_most(limit):
        if limit < 0:
            return 0
        start = odd = runs = 0
        for end, number in enumerate(houses):
            odd += number % 2
            while odd > limit:
                odd -= houses[start] % 2
                start += 1
            # Every start inside the window gives one run ending here.
            runs += end - start + 1
        return runs

    return at_most(k) - at_most(k - 1)
