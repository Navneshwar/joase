def zip_two_queues(people, n):
    order = []
    for left, right in zip(people[:n], people[n:]):
        order += [left, right]
    return order
