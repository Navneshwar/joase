def long_sums(first, second):
    front = end = ListNode()
    carry = 0
    while first and second or carry:
        if first:
            carry, first = carry + first.val, first.next
        if second:
            carry, second = carry + second.val, second.next
        end.next = ListNode(carry % 10)
        end = end.next
        carry //= 10
    return front.next
