def climb_between_photos(heights):
    return max(heights) - min(heights) if max(heights) > min(heights) else -1
