def turn_the_ribbon(head, left, right):
    dummy = ListNode(0,head)
    before = dummy
    for _ in range(left-1):
        before = before.next
    tail = before.next
    # Move each following node to the front of the run.
    for _ in range(right-left-1):
        moved = tail.next
        tail.next = moved.next
        moved.next = before.next
        before.next = moved
    return dummy.next
