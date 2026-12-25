def digit_queries(places):
    answer = []
    for k in places:
        length, count, first = 1, 9, 1
        # Skip all numbers with fewer digits.
        while k > length * count:
            k -= length * count
            length, count, first = length + 1, count * 10, first * 10
        number = first + (k - 1) // length
        answer.append(int(str(number)[(k - 1) % length]))
    return answer
