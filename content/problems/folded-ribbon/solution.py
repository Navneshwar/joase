def folded_ribbon(head):
    if not head:
        return None
    slow, fast = head, head.next
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
    # Cut after the middle and turn the second half.
    back, node, slow.next = None, slow.next, None
    while node:
        node.next, back, node = back, node, node.next
    node = head
    while back:
        # Put one node of the second half between two of the first.
        after, rest = node.next, back.next
        node.next, back.next = back, after
        node, back = after, rest
    return head
