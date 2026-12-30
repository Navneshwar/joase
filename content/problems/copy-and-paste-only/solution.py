def copy_and_paste_only(n):
    presses = 0
    d = 2
    while n > 1:
        # To make the text d times as long you need one copy and d - 1 pastes.
        while n % d == 0:
            presses += d
            n //= d
        d += 1
    return presses
