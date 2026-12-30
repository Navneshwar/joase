def spread_of_all_pieces(numbers):
    def total(values):
        # The sum of the largest value of every piece.
        result, stack = 0, []
        for i, value in enumerate([*values, inf]):
            while stack and values[stack[-1]] < value:
                middle = stack.pop()
                left = stack[-1] if stack else -1
                # So many pieces have this value as their largest one.
                result += values[middle] * (middle - left) * (i - middle)
            stack.append(i)
        return result
    # The smallest value is the largest one with the sign turned.
    return total(numbers) + total([-number for number in numbers])
