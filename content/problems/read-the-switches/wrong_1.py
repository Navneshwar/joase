def read_the_switches(head):
    number = 0
    while head:
        number = number + head.val
        head = head.next
    return number
