def recall_a_batch(head, recalled):
    dummy = ListNode(0,head)
    previous = dummy
    while previous.next:
        if previous.next.val == recalled:
            previous.next = previous.next.next
        else:
            previous = previous.next
    return dummy.next
