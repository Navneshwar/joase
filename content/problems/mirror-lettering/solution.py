def mirror_lettering(text):
    joined = text + "#" + text[::-1]
    lengths = [0] * len(joined)
    for i in range(1, len(joined)):
        length = lengths[i - 1]
        while length and joined[i] != joined[length]:
            length = lengths[length - 1]
        if joined[i] == joined[length]:
            length += 1
        lengths[i] = length
    # The final match is the longest prefix equal to its own reverse.
    return text[lengths[-1]:][::-1] + text
