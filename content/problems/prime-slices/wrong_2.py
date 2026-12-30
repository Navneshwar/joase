def prime_slices(n):
    def is_prime(value):
        if value < 2:
            return False
        # A divisor above the square root has a partner below it.
        return all(value % d for d in range(2, math.isqrt(value) + 1))
    digits = str(n)
    primes = []
    for start in range(len(digits)):
        value = 0
        for digit in digits[start:]:
            value = value * 10 + int(digit)
            if is_prime(value):
                primes.append(value)
    return sorted(set(primes)) or [-1]
