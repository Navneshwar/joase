def many_queues(queues):
    # The number breaks ties, because nodes cannot be compared.
    heap = [(node.val, i, node) for i, node in enumerate(queues) if node]
    heapify(heap)
    front = end = ListNode()
    while heap:
        _, i, node = heappop(heap)
        end.next = node
        end = node
        if node.next:
            heappush(heap, (node.next.val, i, node.next))
    return front.next
