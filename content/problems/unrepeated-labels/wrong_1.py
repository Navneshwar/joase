def unrepeated_labels(head):
    dummy = ListNode(0,head)
    kept = dummy
    while head:
        first = head
        while head and head.val == first.val:
            head = head.next
        if first.next is head:
            kept = first
        else:
            kept.next = first
            first.next = head
            kept = first
    return dummy.next
