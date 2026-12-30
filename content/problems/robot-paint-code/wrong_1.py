def robot_paint_code(number):
    # Keep 32 bits. That also gives a negative number its right form.
    number &= 0xFFFFFFFF
    code = ""
    while number:
        code = "0123456789abcdef"[number & 15] + code
        number >>= 4
    return code
