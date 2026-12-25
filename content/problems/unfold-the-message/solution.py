def unfold_the_message(text):
    pile = []
    current, times = "", 0
    for letter in text:
        if letter.isdigit():
            times = times * 10 + int(letter)
        elif letter == "[":
            pile.append((current, times))
            current, times = "", 0
        elif letter == "]":
            before, count = pile.pop()
            current = before + current * count
        else:
            current += letter
    return current
