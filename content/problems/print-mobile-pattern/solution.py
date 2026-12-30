def print_mobile_pattern(root):
    parts = []
    pending = [root]
    while pending:
        item = pending.pop()
        if isinstance(item, str):
            parts.append(item)
            continue
        parts.append(str(item.val))
        # Queue punctuation along with nodes, in reverse printing order.
        if item.right:
            pending.extend([")", item.right, "("])
        if item.left:
            pending.extend([")", item.left, "("])
        elif item.right:
            parts.append("()")
    return "".join(parts)
