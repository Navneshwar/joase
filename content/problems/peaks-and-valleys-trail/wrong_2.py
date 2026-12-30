def peaks_and_valleys_trail(head):
    first = last = None
    smallest = inf
    place, before, node = 1, head, head.next
    while node.next:
        a, b, c = before.val, node.val, node.next.val
        if a <= b >= c or a >= b <= c:
            if last is None:
                first = place
            else:
                # The smallest distance lies between two neighbours.
                smallest = min(smallest, place - last)
            last = place
        before, node, place = node, node.next, place + 1
    if first == last:
        return [-1, -1]
    return [smallest, last - first]
