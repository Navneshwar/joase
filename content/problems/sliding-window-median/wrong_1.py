def sliding_window_median(numbers, k):
    window = sorted(numbers[:k])
    answer = [window[k // 2]]
    for index in range(k, len(numbers)):
        # Swap the value that leaves for the one that enters.
        window.pop(bisect_left(window, numbers[index - k]))
        insort(window, numbers[index])
        answer.append(window[k // 2])
    return answer
