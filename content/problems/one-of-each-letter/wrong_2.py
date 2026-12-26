def neatest_name_tag(text):
    last = {letter: i for i, letter in enumerate(text)}
    tag = []
    for i, letter in enumerate(text):
        # Drop a larger letter if it comes again later.
        while tag and tag[-1] > letter and last[tag[-1]] > i:
            tag.pop()
        tag.append(letter)
    return "".join(tag)
