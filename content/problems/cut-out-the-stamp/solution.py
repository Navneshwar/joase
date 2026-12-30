def cut_out_the_stamp(text, part):
    stack = []
    for letter in text:
        stack.append(letter)
        # A part can only be complete with the newest letter.
        if letter == part[-1] and "".join(stack[-len(part):]) == part:
            del stack[-len(part):]
    return "".join(stack)
