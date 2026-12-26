def order_the_swatches(head):
    def sort(first):
        if not first or not first.next:
            return first
        slow,fast = first,first.next
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
        right = slow.next
        slow.next = None
        a,b = sort(first),sort(right)
        tail = dummy = ListNode()
        while a and b:
            if a.val <= b.val:
                tail.next,a = a,a.next
            else:
                tail.next,b = b,b.next
            tail = tail.next
        tail.next = a or b
        return dummy.next
    return sort(head)
