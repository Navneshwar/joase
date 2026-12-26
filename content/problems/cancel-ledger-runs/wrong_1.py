def cancel_ledger_runs(head):
    dummy = ListNode(0,head)
    last = {}
    total = 0
    node = dummy
    while node:
        total += node.val
        last[total] = node
        node = node.next
    total = 0
    node = dummy
    while node:
        total += node.val
        # Equal prefix totals enclose a zero-sum run.
        if node.next and node.next.val == 0:
            node.next = node.next.next
        node = node.next
    return dummy.next
