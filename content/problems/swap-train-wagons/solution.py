def swap_train_wagons(train, a, b, other):
    before = train
    for _ in range(a - 1):
        before = before.next
    after = before
    # From a - 1 to b + 1 it is b - a + 2 steps.
    for _ in range(b - a + 2):
        after = after.next
    before.next = other
    while other.next:
        other = other.next
    other.next = after
    return train
