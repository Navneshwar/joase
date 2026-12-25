def turn_the_train(head):
    done = None
    while head and head.next:
        # Save the way forward before the link changes.
        rest = head.next
        head.next = done
        done = head
        head = rest
    return done
