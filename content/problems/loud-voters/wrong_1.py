def loud_voters(votes):
    # At most two parties can have more than a third.
    a = b = None
    count_a = count_b = 0
    for vote in votes:
        if vote == a:
            count_a += 1
        elif vote == b:
            count_b += 1
        elif count_a == 0:
            a, count_a = vote, 1
        elif count_b == 0:
            b, count_b = vote, 1
        else:
            count_a -= 1
            count_b -= 1
    return sorted(p for p in {a, b} if p is not None and votes.count(p) >= len(votes) // 3)
