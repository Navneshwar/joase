def flip_full_bundles(head, k):
    dummy = ListNode(0,head)
    before = dummy
    while True:
        last = before
        for _ in range(k):
            last = last.next
            if not last:
                tail = before.next
                prev = None
                while tail:
                    tail.next,prev,tail = prev,tail,tail.next
                before.next = prev
                return dummy.next
        after = last.next
        previous,current = after,before.next
        old_first = current
        while current is not after:
            following = current.next
            current.next = previous
            previous,current = current,following
        before.next = last
        before = old_first
