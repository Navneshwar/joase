def exchange_end_tags(head, k):
    front = head
    for _ in range(k-1):
        front = front.next
    lead,back = front,head
    while lead.next:
        lead = lead.next
        back = back.next
    front.val,back.val = back.val,front.val
    return head
