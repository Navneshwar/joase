def fix_the_fence(fence):
    unclosed = added = 0
    for post in fence:
        if post == "(":
            unclosed += 1
        elif unclosed:
            unclosed -= 1
        else:
            # A closing post without a partner needs one before it.
            added += 1
    return added + unclosed
