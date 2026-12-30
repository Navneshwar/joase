def popular_colours_ribbon(ribbon, k):
    count = Counter(ribbon)
    for colour in count:
        if count[colour] <= k:
            # No good piece can contain this colour, so cut the ribbon there.
            return max(popular_colours_ribbon(part, k) for part in ribbon.split(colour))
    return len(ribbon)
