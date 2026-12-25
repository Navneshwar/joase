def exponentiation(pairs):
    mod = 10**9 + 7
    answer = []
    for base, power in pairs:
        result = 1
        while power:
            # An odd power needs the current square once more.
            if power % 2:
                result = result * base % mod
            base = base * base % mod
            power //= 2
        answer.append(result % mod)
    return answer
