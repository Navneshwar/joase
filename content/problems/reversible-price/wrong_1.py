def reversible_price(price):
    digits = list(str(price))
    for index, digit in enumerate(digits):
        if digit == '6':
            digits[index] = '9'
            continue
    return int(''.join(digits))
