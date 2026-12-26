def repeating_wallpaper(first, second):
    # With a shared pattern, the order of the two strips makes no difference.
    if first + second != second + first:
        return ""
    return first[:min(len(first), len(second))]
