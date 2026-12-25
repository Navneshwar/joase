def exact_change(coins, amount):
    result, used = [], []

    def pay(start, rest):
        if rest == 0:
            result.append(used[:])
            return
        for i in range(start, len(coins)):
            # The coins are sorted, so all later ones are too large as well.
            if coins[i] > rest:
                break
            used.append(coins[i])
            pay(i + 1, rest - coins[i])
            used.pop()

    pay(0, amount)
    return result
