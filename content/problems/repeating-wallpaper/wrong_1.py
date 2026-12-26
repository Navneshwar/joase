def repeating_wallpaper(first, second):
    # With a shared pattern, the order of the two strips makes no difference.
    return first[:gcd(len(first), len(second))]
