def case_stamps(stamp):
    result = []
    letters = list(stamp)
    def print_from(i):
        if i == len(letters):
            result.append(''.join(letters))
            return
        ch = letters[i]
        if ch.islower():
            for form in (ch.lower(),ch.upper()):
                letters[i] = form
                print_from(i+1)
        else:
            print_from(i+1)
    print_from(0)
    return result
