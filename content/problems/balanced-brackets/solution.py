def balanced_brackets(n):
    result = []

    def write(text, opened, closed):
        if len(text) == 2 * n:
            result.append(text)
            return
        if opened < n:
            write(text + "(", opened + 1, closed)
        if closed < opened:
            write(text + ")", opened, closed + 1)

    write("", 0, 0)
    return result
