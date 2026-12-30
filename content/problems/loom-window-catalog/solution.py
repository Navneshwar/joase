def loom_window_catalog(strip, k):
    needed = 1 << k
    if len(strip) - k + 1 < needed:
        return False
    mask = needed - 1
    seen = set()
    window = 0
    for end, bit in enumerate(strip):
        # The mask drops the bit that just left the window.
        window = ((window << 1) | int(bit)) & mask
        if end + 1 >= k:
            seen.add(window)
    return len(seen) == needed
