def fizzle_out_ab_cd(text):
    stack = []
    for letter in text:
        if stack and stack[-1] + letter in ("AB", "CD"):
            stack.pop()
        else:
            stack.append(letter)
    return "".join(stack)
