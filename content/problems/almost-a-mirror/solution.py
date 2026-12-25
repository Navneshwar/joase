def almost_a_mirror(text):
    def mirror(left, right):
        while left < right:
            if text[left] != text[right]:
                return False
            left, right = left + 1, right - 1
        return True

    left, right = 0, len(text) - 1
    while left < right:
        if text[left] != text[right]:
            # One of these two letters has to go.
            return mirror(left + 1, right) or mirror(left, right - 1)
        left, right = left + 1, right - 1
    return True
