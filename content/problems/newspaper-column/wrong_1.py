def newspaper_column(words, width):
    lines = []
    line, letters = [], 0
    for word in words:
        # len(line) is the number of single spaces a further word would need.
        if letters + len(line) + len(word) > width:
            gaps = len(line)
            for i in range(width - letters):
                # Hand out spaces one by one, from left to right.
                line[i % gaps] += " "
            lines.append("".join(line))
            line, letters = [], 0
        line.append(word)
        letters += len(word)
    lines.append(" ".join(line).ljust(width))
    return lines
