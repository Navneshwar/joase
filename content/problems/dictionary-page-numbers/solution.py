def dictionary_page_numbers(n):
    result = []
    number = 1
    for _ in range(n):
        result.append(number)
        if number * 10 <= n:
            # Go deeper: 1, 10, 100.
            number *= 10
        else:
            # Go to the next sibling, or up and then on.
            while number % 10 == 9 or number + 1 > n:
                number //= 10
            number += 1
    return result
