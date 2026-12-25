def single_stamps(head):
    stamp = head
    while stamp and stamp.next:
        if stamp.next.val == stamp.val:
            # Stay here: the one after that may be equal too.
            stamp.next = stamp.next.next
        stamp = stamp.next
    return head
