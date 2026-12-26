def full_rows_tree(root):
    count = 0
    while root:
        left = right = 1
        a, b = root.left, root.right
        while a:
            a, left = a.left, left + 1
        while b:
            b, right = b.right, right + 1
        if left == right:
            # Both outer edges are equally long, so the tree is full.
            return count + 2 ** left - 1
        # Go into the side that is not surely full.
        a, depth = root.right, 0
        while a:
            a, depth = a.left, depth + 1
        if depth == left - 1:
            count += 2 ** (left - 1)
            root = root.right
        else:
            count += 2 ** (left - 2)
            root = root.left
    return count
