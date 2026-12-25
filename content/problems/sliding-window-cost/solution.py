def sliding_window_cost(numbers, k):
    window = sorted(numbers[:k])
    answer = []
    for index in range(k, len(numbers) + 1):
        middle = window[k // 2]
        # Moving everything to the middle value is cheapest.
        answer.append(sum(abs(value - middle) for value in window))
        if index < len(numbers):
            window.pop(bisect_left(window, numbers[index - k]))
            insort(window, numbers[index])
    return answer
