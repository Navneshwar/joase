def double_the_meter(head):
    if head.val >= 5:
        head = ListNode(0,head)
    digit = head
    while digit:
        # A carry arrives exactly when the next digit is at least five.
        carry = int(digit.next is not None and digit.next.val >= 5)
        digit.val = (2*digit.val + carry) % 10
        digit = digit.next
    return head
