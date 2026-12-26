def read_the_switches(head):
    number = 0
    while head:
        number = 2*number + head.val
        head = head.next
    return number
