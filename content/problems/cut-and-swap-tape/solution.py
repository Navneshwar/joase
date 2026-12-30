def cut_and_swap_tape(a, b):
    @cache
    def possible(x, y):
        if x == y:
            return True
        # Different letters can never match, so stop early.
        if sorted(x) != sorted(y):
            return False
        for i in range(1, len(x)):
            if possible(x[:i], y[:i]) and possible(x[i:], y[i:]):
                return True
            if possible(x[:i], y[-i:]) and possible(x[i:], y[:-i]):
                return True
        return False
    return possible(a, b)
