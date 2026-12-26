def prime_lockers(n):
    if n < 3:
        return 0
    prime = [True] * (n + 1)
    prime[0] = prime[1] = False
    for number in range(2, int(n ** 0.5) + 1):
        if prime[number]:
            # Smaller multiples were crossed out by smaller primes.
            for multiple in range(number * number, n, number):
                prime[multiple] = False
    return sum(prime)
