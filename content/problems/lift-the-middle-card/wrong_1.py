def lift_the_middle_card(head):
    dummy = ListNode(0,head)
    before,fast = dummy,head
    while fast and fast.next and fast.next.next:
        before = before.next
        fast = fast.next.next
    if before.next:
        before.next = before.next.next
    return dummy.next
