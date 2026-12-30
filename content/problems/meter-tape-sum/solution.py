def meter_tape_sum(first, second):
    def digits(node):
        stack = []
        while node:
            stack.append(node.val)
            node = node.next
        return stack

    left, right = digits(first), digits(second)
    head = None
    carry = 0
    while left or right or carry:
        total = carry
        if left:
            total += left.pop()
        if right:
            total += right.pop()
        carry, digit = divmod(total, 10)
        head = ListNode(digit, head)
    return head
