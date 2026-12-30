def shared_light_code(x, y):
    a, b = bin(x)[2:], bin(y)[2:]
    code = ""
    for size in range(1, 32):
        candidate = "0" + "1" * size + "0"
        if candidate in a and candidate in b:
            code = candidate
    if not code:
        return x + y
    def keep(text):
        kept, i = "", 0
        while i < len(text):
            if text.startswith(code, i):
                kept += code
                i += len(code) - 1
            else:
                kept += "0"
                i += 1
        return int(kept, 2)
    return keep(a) + keep(b)
