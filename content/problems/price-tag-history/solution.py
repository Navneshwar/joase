def price_tag_history(tags, questions):
    prices = []
    for time in questions:
        left, right = 0, len(tags)
        while left < right:
            middle = (left + right) // 2
            if tags[middle][0] <= time:
                left = middle + 1
            else:
                right = middle
        # left is the first tag that is too new.
        prices.append(tags[left - 1][1] if left > 0 else -1)
    return prices
