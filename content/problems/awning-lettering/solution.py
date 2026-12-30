def awning_lettering(text, names):
    best = ""
    for name in names:
        if len(name) < len(best) or (len(name) == len(best) and name >= best):
            continue
        matched = 0
        for letter in text:
            if matched < len(name) and letter == name[matched]:
                matched += 1
        if matched == len(name):
            best = name
    return best
