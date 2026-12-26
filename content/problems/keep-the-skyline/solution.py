def keep_the_skyline(head):
    reverse = None
    while head:
        head.next,reverse,head = reverse,head,head.next
    kept = None
    while reverse:
        following = reverse.next
        if kept is None or reverse.val >= kept.val:
            reverse.next = kept
            kept = reverse
        reverse = following
    return kept
