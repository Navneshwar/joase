def restore_the_forks(across, closing):
    position = {value: i for i, value in enumerate(across)}
    end = len(closing)
    def build(lo, hi):
        nonlocal end
        if lo >= hi:
            return None
        end -= 1
        root = TreeNode(closing[end])
        mid = position[root.val]
        root.left = build(lo, mid)
        root.right = build(mid + 1, hi)
        return root
    return build(0, len(across))
