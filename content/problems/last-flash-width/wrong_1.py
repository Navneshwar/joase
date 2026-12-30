def last_flash_width(bits):
    start = 0
    while start < len(bits) - 1:
        start += 2 if bits[start] else 1
    return bits[-1] == 0
