def merge_two_family_trees(a, b):
    def in_order(node, out):
        if node:
            in_order(node.left, out)
            out.append(node.val)
            in_order(node.right, out)
        return out
    left, right = in_order(a, []), in_order(b, [])
    # Both lists are sorted, so merge them.
    merged, i, j = [], 0, 0
    while i < len(left) or j < len(right):
        if j == len(right) or i < len(left) and left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    return merged
