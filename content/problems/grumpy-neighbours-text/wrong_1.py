def grumpy_neighbours_text(text):
    stack = []
    for letter in text:
        # swapcase turns a into A and A into a.
        if stack and stack[-1].lower() == letter.lower():
            stack.pop()
        else:
            stack.append(letter)
    return "".join(stack)
