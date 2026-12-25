def mirror_necklace(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
    # Turn the second half around.
    back = None
    while slow:
        slow.next, back, slow = back, slow, slow.next
    while back:
        if back.val != head.val:
            return False
        back, head = back.next, head.next
    return True
