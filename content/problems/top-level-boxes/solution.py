def top_level_boxes(paths):
    carry = []
    # In sorted order, a box comes before everything inside it.
    for path in sorted(paths):
        # The slash keeps /toy apart from /toys.
        if not carry or not path.startswith(carry[-1] + "/"):
            carry.append(path)
    return carry
