def grumpy_neighbours_text(text):
    out, i = "", 0
    while i < len(text):
        if text[i:i + 2].swapcase()[::-1] == text[i:i + 2] and len(text[i:i + 2]) == 2 and text[i] != text[i + 1]:
            i += 2
        else:
            out += text[i]
            i += 1
    return out
