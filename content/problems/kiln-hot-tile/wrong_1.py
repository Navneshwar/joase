def kiln_hot_tile(heat):
    def hottest_row(column):
        return max(range(len(heat)), key=lambda row: heat[row][column])
    left, right = 0, len(heat[0]) - 1
    while left < right:
        mid = (left + right) // 2
        if heat[hottest_row(mid)][mid] <= heat[hottest_row(mid + 1)][mid + 1]:
            left = mid + 1
        else:
            right = mid
    return [hottest_row(left), left]
