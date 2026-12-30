def mobile_tag_tour(root):
    tags = []
    pending = [root] if root else []
    while pending:
        joint = pending.pop()
        tags.append(joint.val)
        # Push the right branch first so the left one comes off first.
        if joint.right:
            pending.append(joint.left) if joint.left else None
        if joint.left:
            pending.append(joint.left)
    return tags
