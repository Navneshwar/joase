def mirror_brackets_text(text):
    out, inside = "", False
    part = ""
    for c in text:
        if c == "(":
            out, part, inside = out + part, "", True
        elif c == ")":
            out, part = out + part[::-1], ""
        else:
            part += c
    return out + part
