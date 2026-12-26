def neatest_name_tag(text):
    last = {letter: i for i, letter in enumerate(text)}
    tag = []
    for i, letter in enumerate(text):
        if letter in tag:
            continue
        # Drop a larger letter if it comes again later.
        while tag and tag[-1] > letter:
            tag.pop()
        tag.append(letter)
    return "".join(tag)
