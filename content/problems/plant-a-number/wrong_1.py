def plant_a_number(root, value):
    if not root:
        return TreeNode(value)
    if value < root.val:
        root.left = plant_a_number(root.left, value)
    else:
        root.right = plant_a_number(root.right, value)
    return TreeNode(value)
