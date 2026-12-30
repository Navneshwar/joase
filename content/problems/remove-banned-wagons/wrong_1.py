def remove_banned_wagons(banned, head):
    bad = set(banned)
    # The extra node in front makes the first node a normal case.
    front = ListNode(0, head)
    node = front
    while node.next:
        if node.next.val in bad:
            node.next = node.next.next
        node = node.next or node
    return front.next
