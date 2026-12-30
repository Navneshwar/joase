def mirror_paths_to_leaves(root):
    def count(node, odd):
        if not node:
            return 0
        # Each bit says if this digit came an odd number of times.
        odd |= 1 << node.val
        if not node.left and not node.right:
            # At most one digit may be left without a partner.
            return int(odd & (odd - 1) == 0)
        return count(node.left, odd) + count(node.right, odd)
    return count(root, 0)
