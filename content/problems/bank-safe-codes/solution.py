def bank_safe_codes(n):
    mod = 1000000007
    def power(base, times):
        result = 1
        while times:
            if times & 1:
                result = result * base % mod
            # Squaring halves the work in every step.
            base = base * base % mod
            times >>= 1
        return result
    return power(5, (n + 1) // 2) * power(4, n // 2) % mod
