def same_backwards(text):
    left = 0
    right = len(text) - 1
    # A middle stamp always matches itself.
    while left < right:
        if text[left] != text[right]:
            return False
        # Both stamps have been checked.
        left += 1
        right -= 1
    return True
