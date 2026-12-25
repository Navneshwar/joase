def nearest_smaller_values(numbers):
    answer = []
    waiting = []
    for index, value in enumerate(numbers):
        # A value that is not smaller can never help again.
        while waiting and numbers[waiting[-1]] >= value:
            waiting.pop()
        answer.append(waiting[-1] + 1 if waiting else 0)
        waiting.append(index)
    return answer
