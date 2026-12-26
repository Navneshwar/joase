def retire_a_bin(root, key):
    if not root:
        return None
    if key < root.val:
        root.left = retire_a_bin(root.left, key)
    elif key > root.val:
        root.right = retire_a_bin(root.right, key)
    else:
        if not root.left or not root.right:
            return root.left or root.right
        successor = root.right
        while successor.left:
            successor = successor.left
        root.val = successor.val
        root.right = retire_a_bin(root.right, successor.val)
    return root
