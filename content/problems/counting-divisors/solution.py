def counting_divisors(numbers):
    def divisors(number):
        total = 1
        prime = 2
        while prime * prime <= number:
            times = 1
            while number % prime == 0:
                number //= prime
                times += 1
            total *= times
            prime += 1
        # What is left is one more prime.
        return total * 2 if number > 1 else total

    return [divisors(number) for number in numbers]
