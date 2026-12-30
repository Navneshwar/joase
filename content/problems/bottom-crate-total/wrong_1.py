def bottom_crate_total(root):
    level = [root]
    while level:
        total = root.val
        children = []
        for crate in level:
            total += crate.val
            if crate.left:
                children.append(crate.left)
            if crate.right:
                children.append(crate.right)
        level = children
    return total
