def leave_the_line(head, k):
    front = ListNode(0, head)
    ahead = behind = front
    for _ in range(k):
        ahead = ahead.next
    while ahead.next and ahead.next.next:
        ahead, behind = ahead.next, behind.next
    behind.next = behind.next.next
    return front.next
