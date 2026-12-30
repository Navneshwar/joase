def wrong_places_in_line(heights):
    return sum(now != right for now, right in zip(heights, sorted(heights)))
