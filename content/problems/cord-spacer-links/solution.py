def cord_spacer_links(head):
    left = head
    while left.next:
        right = left.next
        spacer = ListNode(gcd(left.val, right.val))
        left.next = spacer
        spacer.next = right
        # Resume at the next original link.
        left = right
    return head
