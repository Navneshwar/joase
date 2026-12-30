def folded_bunting(strip):
    balance = 0
    middle = len(strip) // 2
    for index, letter in enumerate(strip):
        if letter.lower() in 'aeiou':
            balance += 1 if index < middle else -1
    return balance == 0
