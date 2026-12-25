def removal_game(numbers):
    # lead[i]: how far ahead the player to move ends, for the stretch from i.
    lead = [0] * len(numbers)
    for i in range(len(numbers) - 1, -1, -1):
        for j in range(i, len(numbers)):
            if i == j:
                lead[j] = numbers[i]
            else:
                lead[j] = max(numbers[i] - lead[j], numbers[j] - lead[j - 1])
    return (sum(numbers) + lead[-1]) // 2
