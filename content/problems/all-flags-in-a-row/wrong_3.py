def all_flags_in_a_row(rope, flags):
    size, count = len(flags[0]), len(flags)
    need = Counter(set(flags))
    starts = []
    # Pieces of this length can begin at any of these offsets.
    for offset in range(size):
        window = Counter()
        left = offset
        for right in range(offset, len(rope) - size + 1, size):
            piece = rope[right:right + size]
            window[piece] += 1
            # Too many of this piece: let go of pieces on the left.
            while window[piece] > need[piece]:
                window[rope[left:left + size]] -= 1
                left += size
            if right + size - left == size * count:
                starts.append(left)
    return sorted(starts)
