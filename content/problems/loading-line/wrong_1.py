def loading_line(head, cutoff):
    light = ListNode()
    heavy = ListNode()
    first,second = light,heavy
    while head:
        if head.val <= cutoff:
            first.next = head
            first = head
        else:
            second.next = head
            second = head
        head = head.next
    second.next = None
    first.next = heavy.next
    return light.next
