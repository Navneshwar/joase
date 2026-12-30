def tallest_first_tree(heights):
    stack = []
    for height in heights:
        node = TreeNode(height)
        # All smaller nodes at the end go below the new one, on its left.
        while stack and stack[-1].val < height:
            node.right = stack.pop()
        if stack:
            stack[-1].right = node
        stack.append(node)
    return stack[0]
