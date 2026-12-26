def cheque_in_words(amount):
    small = ("Zero One Two Three Four Five Six Seven Eight Nine Ten Eleven Twelve Thirteen Fourteen "
             "Fifteen Sixteen Seventeen Eighteen Nineteen").split()
    tens = "- - Twenty Thirty Forty Fifty Sixty Seventy Eighty Ninety".split()

    def below_thousand(n):
        words = []
        if n >= 100:
            words += [small[n // 100], "Hundred"]
            n %= 100
        if n >= 20:
            words.append(tens[n // 10])
            n %= 10
        if n:
            words.append(small[n])
        return words

    if amount == 0:
        return "Zero"
    words = []
    # Every group of three digits is read the same way.
    for size, name in ((10 ** 9, "Billion"), (10 ** 6, "Million"), (1000, "Thousand"), (1, "")):
        if amount // size:
            words += below_thousand(amount // size) + [name] * (name != "")
            amount %= size
    return " ".join(words)
