def pop_the_letter_pairs(text, x, y):
    def remove(text, pair):
        stack, count = [], 0
        for c in text:
            if stack and stack[-1] + c == pair:
                stack.pop()
                count += 1
            else:
                stack.append(c)
        return "".join(stack), count
    # Always remove the better pair first.
    first, second = ("ab", "ba") if x >= y else ("ba", "ab")
    text, many = remove(text, first)
    text, few = remove(text, second)
    return many * max(x, y) + few * min(x, y)
