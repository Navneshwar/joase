def ticket_insertion(head):
    dummy = ListNode(0)
    while head:
        following = head.next
        before = dummy
        while before.next and before.next.val > head.val:
            before = before.next
        head.next = before.next
        before.next = head
        head = following
    return dummy.next
