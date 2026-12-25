def terrace_view(heights):
    blockers = []
    views = []
    for index, height in enumerate(heights):
        # This terrace hides shorter candidates from future terraces.
        while blockers and heights[blockers[-1]] < height:
            blockers.pop()
        # An imaginary blocker before the row gives the full left span.
        boundary = blockers[-1] if blockers else -1
        views.append(index - boundary - 1)
        blockers.append(index)
    return views
