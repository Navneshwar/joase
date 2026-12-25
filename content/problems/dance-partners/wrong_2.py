def dance_partners(head):
    front = before = ListNode(0, head)
    while before.next and before.next.next:
        a, b = before.next, before.next.next
        # Take care of the rest first, then turn the pair.
        a.next, b.next, before.next = b.next, a, b
        before = b
    return front.next
