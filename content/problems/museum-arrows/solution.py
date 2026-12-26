def museum_arrows(arrows):
    if not arrows:
        return False
    slow = fast = 0
    while arrows[fast] != -1 and arrows[arrows[fast]] != -1:
        slow = arrows[slow]
        fast = arrows[arrows[fast]]
        # In a loop the fast walker catches up with the slow one.
        if slow == fast:
            return True
    return False
