def locker_twice(keys):
    # Read each number as a jump: a shared number is where two paths meet.
    slow = fast = 0
    while True:
        slow = keys[slow]
        fast = keys[keys[fast]]
        if slow == fast:
            break
    finder = 0
    while finder != slow:
        finder = keys[finder]
        slow = keys[slow]
    return finder
