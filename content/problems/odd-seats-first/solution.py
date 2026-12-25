def odd_seats_first(head):
    if not head:
        return None
    odd, even = head, head.next
    start = even
    while even and even.next:
        odd.next = even.next
        odd = odd.next
        even.next = odd.next
        even = even.next
    # Hang the second group behind the first.
    odd.next = start
    return head
