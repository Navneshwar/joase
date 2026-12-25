def mirror_necklace(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
    # Turn the second half around.
    back = None
    while slow:
        slow.next, back, slow = back, slow, slow.next
    while back:
        return back.val == head.val
    return True
