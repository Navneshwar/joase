def exponentiation(pairs):
    mod = 10**9 + 7
    answer = []
    for base, power in pairs:
        result = 1
        while power:
            # An odd power needs the current square once more.
            result = result * base % mod
            power -= 1
        answer.append(result % mod)
    return answer
