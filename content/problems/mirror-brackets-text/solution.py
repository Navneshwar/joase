def mirror_brackets_text(text):
    stack = [""]
    for c in text:
        if c == "(":
            stack.append("")
        elif c == ")":
            inner = stack.pop()
            # The part around it goes on with the turned text.
            stack[-1] += inner[::-1]
        else:
            stack[-1] += c
    return stack[0]
