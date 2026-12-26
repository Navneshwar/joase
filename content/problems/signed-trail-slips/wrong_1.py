def signed_trail_slips(root, target):
    found = []
    trail = []
    def visit(node, remaining):
        if not node:
            return
        trail.append(node.val)
        remaining -= node.val
        if remaining == 0:
            found.append(trail.copy())
        visit(node.left, remaining)
        visit(node.right, remaining)
        trail.pop()
    visit(root, target)
    return found
