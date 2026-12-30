def rumour_through_the_tree(root, start):
    near = defaultdict(list)
    stack = [root]
    while stack:
        node = stack.pop()
        for child in (node.left, node.right):
            if child:
                # The rumour travels in both directions.
                near[node.val].append(child.val)
                near[child.val].append(node.val)
                stack.append(child)
    seen, level, minutes = {start}, [start], -1
    while level:
        minutes += 1
        level = [other for value in level for other in near[value] if other not in seen]
        seen.update(level)
    return minutes
