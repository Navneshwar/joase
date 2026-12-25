def one_queue(first, second):
    front = end = ListNode()
    while first and second:
        if first.val <= second.val:
            end.next, first = first, first.next
        else:
            end.next, second = second, second.next
        end = end.next
    # One queue is empty. The other is already in order.
    end.next = first or second
    return front.next
