def awl_stitch_code(n, k):
    card = []
    for position in range(n):
        # Each allowed mark starts an equally sized block of completions.
        block = 2 ** (n - position - 1)
        for mark in "abc":
            if card and mark == card[-1]:
                continue
            if k <= block:
                card.append(mark)
                break
            k -= block
        else:
            return ""
    return "".join(card)
