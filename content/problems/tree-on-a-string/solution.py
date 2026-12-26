def tree_on_a_string(root):
    node = root
    while node:
        if node.left:
            # The last node of the left side comes right before the right side.
            last = node.left
            while last.right:
                last = last.right
            last.right = node.right
            node.right = node.left
            node.left = None
        node = node.right
    return root
