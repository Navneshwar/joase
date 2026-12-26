def orchard_beacons(root):
    count = 0
    def state(node):
        nonlocal count
        if not node:
            return 'lit'
        children = (state(node.left), state(node.right))
        if 'dark' in children:
            count += 1
            return 'beacon'
        return 'lit' if 'beacon' in children else 'dark'
    root_state = state(root)
    return count + (root_state == 'dark')
