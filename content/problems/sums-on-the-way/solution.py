def sums_on_the_way(root, target):
    seen = Counter([0])

    def count(node, total):
        if not node:
            return 0
        total += node.val
        found = seen[total - target]
        seen[total] += 1
        found += count(node.left, total) + count(node.right, total)
        # Leaving this branch: its totals no longer apply.
        seen[total] -= 1
        return found

    return count(root, 0)
