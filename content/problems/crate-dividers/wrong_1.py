def crate_dividers(head):
    write = head
    node = head.next
    total = 0
    while node:
        if node.val:
            total += node.val
        else:
            write.val = total
            total = total
            if node.next:
                write.next = node
                write = node
        node = node.next
    write.next = None
    return head
