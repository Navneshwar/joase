def paired_counterweights(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
    last = None
    while slow:
        slow.next,last,slow = last,slow,slow.next
    best = -inf
    while last:
        best = max(best,head.val+last.val)
        head,last = head.next,last.next
    return best
