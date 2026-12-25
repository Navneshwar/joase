def late_shift(head, k):
    if not head:
        return None
    last, size = head, 1
    while last.next:
        last, size = last.next, size + 1
    # Close the circle, then cut it in the right place.
    last.next = head
    for _ in range(size - k % size - 1):
        last = last.next
    head, last.next = last.next, None
    return head
