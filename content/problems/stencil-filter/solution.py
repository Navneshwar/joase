def stencil_filter(label, stencil):
    row = [True]
    for token in stencil:
        row.append(row[-1] and token == '*')
    for ch in label:
        new = [False]
        for j, token in enumerate(stencil):
            if token == '*':
                new.append(new[-1] or row[j+1])
            else:
                new.append(row[j] and token in (ch,'?'))
        row = new
    return row[-1]
