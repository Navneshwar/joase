def one_swap_to_match(text, goal):
    if len(text) != len(goal):
        return False
    if text == goal:
        # Swapping two equal letters changes nothing.
        return len(set(text)) < len(text)
    different = [(a, b) for a, b in zip(text, goal) if a != b]
    return len(different) == 2 and different[0] == different[1][::-1]
